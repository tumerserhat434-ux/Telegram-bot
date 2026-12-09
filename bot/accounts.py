"""X hesap havuzu: her hesabın kendi oturumu, proxy'si, giriş döngüsü, molası ve hata durumu."""
import asyncio
import logging
import time
from pathlib import Path

from .utils import mask_proxy, normalize_proxy
from .xclient import (
    AccountLocked,
    AccountSuspended,
    LoginCancelled,
    LoginError,
    TooManyRequests,
    Unauthorized,
    XAccount,
    explain,
)

log = logging.getLogger(__name__)
FATAL = (AccountLocked, AccountSuspended, Unauthorized, LoginError)


class Account:
    def __init__(self, acc_id: int, x: XAccount, notify, on_login):
        self.id = acc_id
        self.x = x
        self._notify = notify
        self._on_login = on_login
        self.paused_until = 0.0
        self.pause_reason: str | None = None
        self.strikes = 0
        self.last_error: str | None = None
        self.logging_in = False
        self.login_failures = 0
        self.next_login_at = 0.0
        self._login_wake = asyncio.Event()
        self.task: asyncio.Task | None = None

    @property
    def label(self) -> str:
        return self.x.label

    async def notify(self, text: str):
        await self._notify(f"[{self.label}] {text}")

    @property
    def ready(self) -> bool:
        return self.x.logged_in and time.time() >= self.paused_until

    def status(self) -> str:
        if not self.x.configured and not self.x.logged_in:
            return "noacc"
        if self.x.codes.waiting:
            return "code"
        if not self.x.logged_in:
            return "login" if self.logging_in or self.next_login_at <= time.time() else "error"
        if time.time() < self.paused_until:
            return "limited"
        return "ready"

    async def pause(self, seconds: float, reason: str, tell=True):
        self.paused_until = max(self.paused_until, time.time() + seconds)
        self.pause_reason = reason
        if tell:
            await self.notify(f"🛑 {reason}\n⏳ {max(1, int(seconds / 60))} dk mola, sonra kendiliğinden devam eder.")

    async def rate_limited(self, e: TooManyRequests, where: str):
        self.strikes += 1
        reset = getattr(e, "rate_limit_reset", None)
        backoff = min(15 * 60 * 2 ** (self.strikes - 1), 4 * 3600)
        if reset and self.strikes == 1:
            wait = max(60, reset - time.time() + 30)   # X ne zaman açılacağını söyledi: ona uy
        else:
            wait = max(backoff, (reset - time.time() + 30) if reset else 0)
        await self.pause(wait, f"X istek sınırına takıldı ({where}).", tell=self.strikes >= 2 or wait > 20 * 60)

    async def handle_fatal(self, e: Exception):
        """Oturum kullanılamaz hale geldi: girişi düşür, ne yapılacağını söyle."""
        self.x.me = None
        self.last_error = str(e) if isinstance(e, LoginError) else explain(e)
        self.next_login_at = time.time() + 7 * 24 * 3600   # elle Giriş'e basılana kadar deneme yok
        await self.notify(f"❌ Hesap devre dışı kaldı.\n{self.last_error}")

    def force_login(self):
        self.next_login_at = 0
        self.paused_until = 0
        self.strikes = 0
        self.x.me = None
        self._login_wake.set()

    async def _wait(self, seconds):
        self._login_wake.clear()
        try:
            await asyncio.wait_for(self._login_wake.wait(), max(0, seconds))
        except asyncio.TimeoutError:
            pass

    async def login_loop(self):
        while True:
            if self.x.logged_in or not self.x.configured:
                await self._wait(30)
                continue
            wait = self.next_login_at - time.time()
            if wait > 0:
                await self._wait(min(wait, 60))
                continue
            self.logging_in = True
            try:
                me = await self.x.login()
            except LoginCancelled:
                self.logging_in = False
                continue          # bilgiler değişti: hemen yeni bilgilerle dene
            except Exception as e:  # noqa: BLE001
                log.exception("X giriş hatası (hesap %s)", self.id)
                self.logging_in = False
                if isinstance(e, FATAL):
                    await self.handle_fatal(e)
                    continue
                self.login_failures += 1
                minutes = min(30 * 2 ** (self.login_failures - 1), 360)
                if getattr(e, "retry_after", None):
                    minutes = max(minutes, int(e.retry_after / 60))
                self.next_login_at = time.time() + minutes * 60
                self.last_error = explain(e)
                await self.notify(f"❌ Giriş yapılamadı.\n{self.last_error}\n⏳ {minutes} dk sonra tekrar denenecek.")
                continue
            self.logging_in = False
            self.login_failures, self.last_error = 0, None
            await self._notify(f"✅ X hesabına bağlandı: @{me['username']} ({me['name']})")
            self._on_login(self)


class Manager:
    def __init__(self, db, vault, sessions_dir: Path, notify):
        self.db = db
        self.vault = vault
        self.sessions_dir = sessions_dir
        self.notify = notify
        self.accounts: dict[int, Account] = {}
        self.listeners: list = []          # giriş olunca çağrılır (motor/planlayıcıyı uyandırmak için)

    def _on_login(self, acc: Account):
        for fn in self.listeners:
            fn(acc)

    def sync(self):
        """Veritabanındaki hesaplarla çalışan hesapları eşitler, giriş döngülerini başlatır."""
        rows = {r["id"]: r for r in self.db.accounts()}
        for aid in list(self.accounts):
            if aid not in rows:
                acc = self.accounts.pop(aid)
                acc.x.codes.cancel()
                if acc.task:
                    acc.task.cancel()
        for aid in rows:
            if aid not in self.accounts:
                x = XAccount(aid, self.db, self.vault, self.sessions_dir / f"{aid}.json", self.notify)
                acc = Account(aid, x, self.notify, self._on_login)
                self.accounts[aid] = acc
                try:
                    acc.task = asyncio.get_running_loop().create_task(acc.login_loop())
                except RuntimeError:
                    pass   # döngü yok (test): giriş döngüsü başlatılmaz

    def get(self, aid) -> Account | None:
        try:
            return self.accounts.get(int(aid))
        except (TypeError, ValueError):
            return None

    def all(self) -> list[Account]:
        return [self.accounts[k] for k in sorted(self.accounts)]

    def reply_account(self) -> Account | None:
        acc = self.get(self.db.get("reply_account"))
        if acc is None and self.accounts:
            acc = self.all()[0]
        return acc

    def by_username(self, username: str) -> Account | None:
        u = username.lstrip("@").lower()
        for a in self.all():
            names = {(a.x.me or {}).get("username", "").lower(), (a.x.get("last_username") or "").lower(),
                     (a.x.get("x_user") or "").lower()}
            if u and u in names:
                return a
        return None

    # ---------- proxy ----------
    def check_proxy(self, raw: str, for_id: int | None = None) -> tuple[str, str | None]:
        """Proxy'yi normalleştirir. Başka hesapta kullanılıyorsa ValueError; proxy'siz ikinci hesapta uyarı döner."""
        p = normalize_proxy(raw)
        key = _proxy_key(p)
        warn = None
        for a in self.all():
            if a.id == for_id:
                continue
            other = a.x.proxy()
            if p and _proxy_key(other) == key:
                raise ValueError(f"Bu proxy {a.label} hesabında kullanılıyor. Her hesaba farklı proxy gir.")
            if not p and not other:
                warn = (f"⚠️ {a.label} hesabı da proxy'siz: iki hesap aynı IP'den (sunucu IP'si) bağlanacak. "
                        "Her hesaba ayrı proxy önerilir.")
        return p, warn


def _proxy_key(p: str) -> str:
    """Aynı proxy farklı yazılmış olsa da eşleşsin: kullanıcı + host + port."""
    if not p:
        return ""
    from urllib.parse import urlsplit
    try:
        u = urlsplit(normalize_proxy(p))
        return f"{u.username or ''}@{(u.hostname or '').lower()}:{u.port}"
    except ValueError:
        return p


__all__ = ["Account", "Manager", "FATAL", "mask_proxy"]
