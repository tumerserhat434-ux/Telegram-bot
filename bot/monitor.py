"""Çok hesaplı takip & yorum motoru.

- Hedef listesi tek: tüm Instagram hesapları aynı listeyle çalışır.
- Kontrol: her turda hedefler hazır hesaplara bölünür ve hesaplar PARALEL kontrol eder
  (yeni reels'i bir hesabın görmesi yeterli).
- Taramada 429 yiyen hesap sadece taramadan çekilir (hedefleri diğerleri bölüşür),
  yorum yapmaya devam eder. Yorumda kısıtlanırsa tamamen molaya girer.
- Yorum: yeni reels bulununca `per_reel` kadar hesap (en uzun süredir yorum atmamış olanlar,
  böylece hesaplar sırayla döner) aralarında `gap_sec` saniye boşlukla, her biri FARKLI bir
  yorumla yorum atar. per_reel=0 ise tüm hazır hesaplar atar.
"""
import asyncio
import logging
import os
import random
import time
from datetime import datetime, timedelta, timezone
from typing import Callable

from instagrapi.exceptions import (
    BadPassword,
    ChallengeRequired,
    ClientThrottledError,
    FeedbackRequired,
    PleaseWaitFewMinutes,
    UserNotFound,
)

from .db import DB

log = logging.getLogger(__name__)

DEFAULTS = {
    "interval_min": 2,     # tur arası (dakika)
    "gap_sec": 15,         # aynı reels'e hesaplar arası yorum boşluğu (sn)
    "daily_limit": 40,     # hesap başına 24 saatte en fazla yorum
    "hourly_checks": 90,   # hesap başına saatte en fazla hedef kontrolü (Instagram 429 sınırı)
    "per_reel": 2,         # bir reels'e kaç hesap yorum atsın (0 = hepsi); hesaplar sırayla döner
    "running": 1,
}
MAX_AGE = timedelta(hours=24)  # bundan eski reels'e asla yorum atılmaz
LOGIN_TIMEOUT = 5 * 60  # tek giriş denemesi için üst sınır (sn)
CALL_TIMEOUT = 150         # tek bir Instagram işlemi en fazla (sn)
ROUND_EXTRA = 10 * 60      # tahmini tur süresine eklenen pay (sn)
MAX_NEW_AT_ONCE = 3        # bir hedefte aynı anda bundan fazla "yeni" reels = anormallik


def _utc(dt: datetime) -> datetime:
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt


def _now_str() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def _limited(e: Exception) -> bool:
    if isinstance(e, (PleaseWaitFewMinutes, FeedbackRequired, ClientThrottledError)):
        return True
    resp = getattr(e, "response", None)
    return getattr(resp, "status_code", None) == 429 or "429" in str(e) or "too many" in str(e).lower()


class Worker:
    """Havuzdaki tek bir Instagram hesabı ve çalışma durumu."""

    def __init__(self, row, insta):
        self.username = row["username"]
        self.active = bool(row["active"])
        self.proxy = row["proxy"] or ""
        self.fingerprint = (row["password"], row["proxy"], row["sessionid"])
        self.insta = insta
        self.lock = asyncio.Lock()          # instagrapi istemcisi aynı anda tek iş yapsın
        self.paused_until = 0.0             # tam mola (yorum dahil)
        self.limit_strikes = 0
        self.scan_paused_until = 0.0        # sadece tarama molası, yorum devam
        self.scan_strikes = 0
        self.login_failures = 0
        self.next_login_at = 0.0
        self.logging_in = False
        self.login_started = 0.0
        self.last_error: str | None = None
        self.login_task: asyncio.Task | None = None
        self.login_wake = asyncio.Event()

    @property
    def ready(self) -> bool:
        return self.active and self.insta.logged_in and time.time() >= self.paused_until

    @property
    def can_scan(self) -> bool:
        return self.ready and time.time() >= self.scan_paused_until

    def status(self) -> str:
        if not self.active:
            return "off"
        if self.insta.codes.waiting:
            return "code"
        if self.insta.logged_in:
            now = time.time()
            if now < self.paused_until:
                return "limited"
            return "scanrest" if now < self.scan_paused_until else "ready"
        return "login" if self.logging_in or self.next_login_at <= time.time() else "error"

    async def call(self, fn, *args, timeout: float | None = None, **kwargs):
        timeout = timeout or CALL_TIMEOUT
        async with self.lock:
            try:
                return await asyncio.wait_for(asyncio.to_thread(fn, *args, **kwargs), timeout)
            except asyncio.TimeoutError:
                raise TimeoutError(f"Instagram {int(timeout)} sn içinde cevap vermedi (proxy yavaş/kopuk olabilir)")


class Engine:
    def __init__(self, db: DB, notify, make_insta: Callable):
        self.db = db
        self.notify = notify            # async def notify(text)
        self.make_insta = make_insta    # row -> Insta
        self.workers: dict[str, Worker] = {}
        self.processing: set[str] = set()
        self.last_round: float | None = None
        self.round_estimate = 0.0       # bir turun tahmini süresi (sn)
        self.checking = False
        self._wake = asyncio.Event()
        self._tasks: set[asyncio.Task] = set()

    # ---------- yardımcılar ----------
    def setting(self, key) -> int:
        return int(self.db.get(key, DEFAULTS[key]))

    def wake(self):
        self._wake.set()

    def _spawn(self, coro):
        t = asyncio.create_task(coro)
        self._tasks.add(t)
        t.add_done_callback(self._tasks.discard)
        return t

    async def _sleep(self, seconds):
        self._wake.clear()
        try:
            await asyncio.wait_for(self._wake.wait(), timeout=max(0, seconds))
        except asyncio.TimeoutError:
            pass

    def check_spacing(self) -> float:
        """Bir hesabın iki hedef kontrolü arasındaki bekleme (sn)."""
        return 3600 / max(1, self.setting("hourly_checks"))

    async def scan_throttle(self, w: Worker):
        """Taramada 429: hesap sadece taramadan çekilir, yorum yapmaya devam eder."""
        w.scan_strikes += 1
        minutes = min(30 * 2 ** (w.scan_strikes - 1), 240)
        w.scan_paused_until = time.time() + minutes * 60
        w.last_error = f"Taramada 429, {minutes} dk sadece tarama molası (yorum devam ediyor)"
        others = sum(1 for x in self.workers.values() if x is not w and x.can_scan)
        await self.notify(
            f"⏸ @{w.username} taramada yavaşlatıldı (429). {minutes} dk tarama yapmayacak, "
            f"hedefleri diğer {others} hesap bölüşecek. Yorum yapmaya devam ediyor."
            + ("" if others else "\n⚠️ Şu an tarama yapabilecek başka hesap yok.")
        )

    async def throttle(self, w: Worker, where: str):
        """Instagram yorumu kısıtladı: hesabı giderek artan sürelerle tamamen dinlendir."""
        w.limit_strikes += 1
        minutes = min(30 * 2 ** (w.limit_strikes - 1), 240)
        w.paused_until = time.time() + minutes * 60
        w.last_error = f"Instagram kısıtladı (429), {minutes} dk mola"
        await self.notify(
            f"🛑 @{w.username} Instagram tarafından yavaşlatıldı ({where}). {minutes} dk dinlenecek, "
            "diğer hesaplar devam ediyor.\nSık oluyorsa: Ayarlar → saatlik kontrol sayısını düşür veya hesap ekle."
        )

    def ready_workers(self) -> list[Worker]:
        return [w for w in self.workers.values() if w.ready]

    def scan_workers(self) -> list[Worker]:
        return [w for w in self.workers.values() if w.can_scan]

    # ---------- hesap havuzu ----------
    def sync(self):
        """Veritabanındaki hesap listesiyle çalışan hesapları eşitler."""
        rows = {r["username"]: r for r in self.db.ig_accounts()}
        for u in list(self.workers):
            if u not in rows:
                self._drop(u)
        for u, row in rows.items():
            w = self.workers.get(u)
            fp = (row["password"], row["proxy"], row["sessionid"])
            if w is None or w.fingerprint != fp:
                if w:
                    self._drop(u)
                self.workers[u] = Worker(row, self.make_insta(row))
            else:
                w.active = bool(row["active"])
        self.ensure_logins()

    def rename(self, old: str, new: str):
        """Kullanıcı adı Instagram'da değiştirildi: çalışan hesabı ve kayıtları yeni ada taşı."""
        self.db.ig_rename(old, new)
        w = self.workers.pop(old, None)
        if w:
            w.username = new
            self.workers[new] = w

    def _drop(self, username):
        w = self.workers.pop(username, None)
        if w and w.login_task:
            w.login_task.cancel()

    def ensure_logins(self):
        for w in self.workers.values():
            if w.active and not w.insta.logged_in and not (w.login_task and not w.login_task.done()):
                w.login_task = self._spawn(self._login_loop(w))

    def new_device(self, username: str) -> str | None:
        """Hesaba yeni telefon verip tekrar giriş yaptırır; yeni cihazın adını döner."""
        w = self.workers.get(username)
        if not w:
            return None
        if w.login_task and not w.login_task.done():
            w.login_task.cancel()
        w.insta.new_device()
        w.login_failures, w.last_error = 0, None
        self.force_login(username)
        return w.insta.device_name()

    def force_login(self, username: str | None = None):
        for w in self.workers.values():
            if username in (None, w.username) and w.active:
                w.insta.logged_in = False
                w.next_login_at = 0
                w.paused_until = 0
                w.scan_paused_until = 0
                w.login_wake.set()
        self.ensure_logins()

    def provide_code(self, username: str | None, code: str) -> str | None:
        """Kodu bekleyen hesaba iletir; hangi hesaba gittiğini döner."""
        waiting = [w for w in self.workers.values() if w.insta.codes.waiting]
        if username:
            waiting = [w for w in waiting if w.username == username]
        if len(waiting) != 1:
            return None
        return waiting[0].username if waiting[0].insta.codes.provide(code) else None

    def waiting_codes(self) -> list[str]:
        return [w.username for w in self.workers.values() if w.insta.codes.waiting]

    async def _safe_notify(self, text: str):
        try:
            await self.notify(text)
        except Exception as e:  # noqa: BLE001  (Telegram'a ulaşılamasa bile giriş döngüsü sürsün)
            log.warning("Bildirim gönderilemedi: %s", e)

    async def _login_loop(self, w: Worker):
        """Hesabın giriş döngüsü. Beklenmedik bir hata olsa bile ölmez; ölürse watchdog yeniden başlatır."""
        while w.active and not w.insta.logged_in and self.workers.get(w.username) is w:
            try:
                await self._login_attempt(w)
            except asyncio.CancelledError:
                raise
            except Exception as e:  # noqa: BLE001
                log.exception("@%s giriş döngüsü hatası", w.username)
                w.logging_in = False
                w.last_error = f"Giriş döngüsü hatası: {e}"[:400]
                w.next_login_at = time.time() + 300

    async def _login_attempt(self, w: Worker):
        wait = w.next_login_at - time.time()
        if wait > 0:
            w.login_wake.clear()
            try:
                await asyncio.wait_for(w.login_wake.wait(), timeout=wait)
            except asyncio.TimeoutError:
                pass
            return
        w.logging_in = True
        w.login_started = time.time()
        try:
            ok = await w.call(w.insta.login, timeout=LOGIN_TIMEOUT)
            err = None
        except Exception as e:  # noqa: BLE001
            log.exception("@%s giriş hatası", w.username)
            ok, err = False, e
        finally:
            w.logging_in = False
        if ok:
            w.login_failures, w.last_error = 0, None
            await self._safe_notify(f"✅ @{w.username} Instagram'a bağlandı.")
            self.wake()
            return
        w.login_failures += 1
        minutes = min(30 * 2 ** (w.login_failures - 1), 240)
        detail = f"{type(err).__name__}: {str(err)[:150]}" if err else ""
        text = str(err).lower() if err else ""
        checkpoint = isinstance(err, ChallengeRequired) or "challenge" in text or "checkpoint" in text
        if checkpoint:
            # Elle doğrulama bitmeden tekrar denemek hesabı daha şüpheli gösterir: otomatik deneme yok
            minutes = None
            reason = ("Instagram bu hesap için ELLE DOĞRULAMA istiyor. Instagram uygulamasında (veya "
                      "instagram.com'da) bu hesaba gir, çıkan doğrulamayı tamamla (kod / 'Bendim' / şifre "
                      "yenileme), sonra panelden Giriş'e bas.")
        elif err is not None and _limited(err):
            reason = "Instagram girişleri geçici olarak engelledi (429). Proxy'yi değiştir veya bekle."
        elif isinstance(err, BadPassword):
            reason = ("Instagram 'şifre hatalı' dedi. Şifre doğruysa Instagram bu IP'den (proxy) gelen girişe "
                      "güvenmiyor: uygulamada 'Bendim' onayı ver, proxy'yi test et (IP sabit olmalı) veya değiştir.")
        elif isinstance(err, TimeoutError):
            reason = (f"Giriş {LOGIN_TIMEOUT // 60} dakikada bitmedi: proxy çok yavaş/kopuk ya da Instagram "
                      "cevap vermiyor. Panelden proxy'yi test et.")
        elif err is not None and ("proxy" in text or isinstance(err, OSError)):
            reason = "Proxy'ye bağlanılamadı. Panelden proxy'yi test et."
        else:
            reason = "Giriş yapılamadı." if err else "Doğrulama kodu gelmedi."
        if detail:
            reason += f"\nInstagram: {detail}"
        w.next_login_at = time.time() + (minutes * 60 if minutes else 7 * 24 * 3600)
        w.last_error = reason[:400]
        wait_text = (f"⏳ {minutes} dk sonra tekrar denenecek (panelden hemen deneyebilirsin)." if minutes
                     else "⏸ Otomatik deneme yapılmayacak. Doğrulamayı tamamlayınca panelden Giriş'e bas.")
        await self._safe_notify(f"❌ @{w.username} giriş yapamadı.\n{reason}\n{wait_text}")

    # ---------- ana döngü ----------
    async def watchdog(self):
        """Her şeye rağmen döngü takılırsa süreci kapatır; systemd botu 10 sn'de yeniden başlatır."""
        started = time.time()
        while True:
            await asyncio.sleep(60)
            try:
                self.ensure_logins()   # giriş görevi bir şekilde durduysa yeniden başlat
            except Exception:  # noqa: BLE001
                log.exception("ensure_logins hatası")
            if not self.setting("running") or not self.ready_workers() or not self.db.accounts(only_active=True):
                continue
            last = self.last_round or started
            limit = self.setting("interval_min") * 60 + self.round_estimate + ROUND_EXTRA + 10 * 60
            if time.time() - last > limit:
                log.error("Watchdog: %d sn'dir tarama yok, yeniden başlatılıyor", int(time.time() - last))
                await self.notify("🔁 Sistem takıldı, otomatik olarak yeniden başlatılıyor...")
                await asyncio.sleep(2)
                os._exit(1)

    async def run_forever(self):
        self._spawn(self.watchdog())
        self.sync()
        for reel in self.db.pending_reels():
            self._spawn(self.process_reel(dict(reel)))
        while True:
            try:
                if self.setting("running"):
                    await self.check_round()
            except Exception as e:  # noqa: BLE001
                log.exception("Döngü hatası")
                await self.notify(f"❗ Hata: {type(e).__name__}: {e}")
            base = self.setting("interval_min") * 60
            await self._sleep(base + random.uniform(0, base * 0.15))

    async def check_round(self):
        self.ensure_logins()
        ready = self.scan_workers()
        targets = list(self.db.accounts(only_active=True))
        if not ready or not targets:
            return
        random.shuffle(ready)
        random.shuffle(targets)
        buckets: dict[str, list] = {w.username: [] for w in ready}
        for i, t in enumerate(targets):
            buckets[ready[i % len(ready)].username].append(t)
        self.round_estimate = max(len(b) for b in buckets.values()) * self.check_spacing()
        timeout = self.round_estimate + ROUND_EXTRA
        self.checking = True
        try:
            await asyncio.wait_for(
                asyncio.gather(*(self._check_bucket(w, buckets[w.username]) for w in ready)),
                timeout,
            )
        except asyncio.TimeoutError:
            log.warning("Tarama turu %d sn'de bitmedi, yarıda kesildi", timeout)
        finally:
            self.checking = False
        self.last_round = time.time()

    async def _check_bucket(self, w: Worker, targets):
        for i, acc in enumerate(targets):
            if not w.can_scan:
                return
            if i:
                spacing = self.check_spacing()
                await asyncio.sleep(spacing + random.uniform(0, min(10, spacing * 0.3)))
            username = acc["username"]
            try:
                await self.check_target(w, acc)
                self.db.update_account(username, last_checked=_now_str(), last_error=None)
                w.scan_strikes = 0
            except UserNotFound:
                self.db.update_account(username, active=0, last_checked=_now_str(), last_error="Hesap bulunamadı")
                await self.notify(f"🚫 @{username} bulunamadı, pasife alındı.")
            except Exception as e:  # noqa: BLE001
                if _limited(e):
                    await self.scan_throttle(w)
                    return
                log.exception("@%s kontrol hatası (%s)", username, w.username)
                self.db.update_account(username, last_checked=_now_str(),
                                       last_error=f"{type(e).__name__}: {e}"[:200])

    async def check_target(self, w: Worker, acc):
        username = acc["username"]
        user_id = acc["user_id"]
        if not user_id:
            user_id = await w.call(w.insta.user_id, username)
            self.db.update_account(username, user_id=user_id)

        reels = await w.call(w.insta.latest_reels, user_id)
        if not reels:
            return  # boş cevap: başlangıç noktası ayarlama (sonra eski reels'ler "yeni" sanılmasın)
        newest_pk = str(reels[0].pk)
        last_pk = acc["last_pk"]

        # Güvenlik: sadece listeye eklendikten SONRA ve son MAX_AGE içinde atılan reels'ler
        added = datetime.strptime(acc["added_at"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
        cutoff = max(added, datetime.now(timezone.utc) - MAX_AGE)
        new = [m for m in reels if _utc(m.taken_at) > cutoff]
        if last_pk not in (None, "0"):
            new = [m for m in new if int(m.pk) > int(last_pk)]
        if len(new) > MAX_NEW_AT_ONCE:
            log.warning("@%s: aynı anda %d yeni reels görüldü, sadece en yenisi alınıyor", username, len(new))
            new = new[:1]

        for m in reversed(new):  # eskiden yeniye
            if self.db.add_reel(str(m.pk), str(m.id), username, m.code):
                log.info("Yeni reels: @%s %s (%s buldu)", username, m.code, w.username)
                self._spawn(self.process_reel(
                    {"media_pk": str(m.pk), "media_id": str(m.id), "target": username, "code": m.code}))
        self.db.update_account(username, last_pk=newest_pk)

    # ---------- yorum ----------
    @staticmethod
    def pick_comment(pool: list[str], used: set[str], last: str | None) -> str:
        for cands in ([c for c in pool if c not in used and c != last],
                      [c for c in pool if c not in used],
                      [c for c in pool if c != last],
                      pool):
            if cands:
                return random.choice(cands)
        raise ValueError("Yorum havuzu boş")

    async def process_reel(self, reel: dict):
        pk, target, code = reel["media_pk"], reel["target"], reel["code"]
        if pk in self.processing:
            return
        self.processing.add(pk)
        link = f"https://www.instagram.com/reel/{code}/"
        try:
            pool = [c["text"] for c in self.db.comments()]
            if not pool:
                await self.notify(f"🎬 @{target} yeni reels attı ama yorum havuzu boş!\n{link}")
                self.db.reel_done(pk)
                return
            used = set(self.db.comments_on(pk))
            limit = self.setting("daily_limit")
            per_reel = self.setting("per_reel")
            workers = [w for w in self.workers.values()
                       if w.ready and not self.db.has_commented(pk, w.username)
                       and self.db.comment_count_since(24, w.username) < limit]
            # sıra: en uzun süredir yorum atmamış hesap önce (hiç atmamışlar en başta)
            random.shuffle(workers)
            workers.sort(key=lambda w: self.db.last_comment_at(w.username))
            if per_reel > 0:
                workers = workers[:max(0, per_reel - len(used))]
            results: list[tuple[str, str | None, str | None]] = []
            if not workers and not used:
                results.append(("—", None, "yorum atabilecek hesap yok (hepsi bağlı değil, molada veya limiti dolu)"))
            first = True
            for w in workers:
                if not w.ready:
                    results.append((w.username, None, "bağlı değil / molada"))
                    continue
                await asyncio.sleep(random.uniform(2, 5) if first else self.setting("gap_sec") + random.uniform(0, 3))
                first = False
                text = self.pick_comment(pool, used, self.db.last_comment_of(w.username))
                try:
                    await w.call(w.insta.comment, reel["media_id"], text)
                    w.limit_strikes = 0
                    self.db.log_comment(pk, target, code, text, w.username)
                    used.add(text)
                    results.append((w.username, text, None))
                except Exception as e:  # noqa: BLE001
                    if _limited(e):
                        await self.throttle(w, "yorum")
                        results.append((w.username, None, "Instagram kısıtladı (mola)"))
                    else:
                        log.exception("@%s yorum hatası", w.username)
                        results.append((w.username, None, f"{type(e).__name__}: {e}"[:120]))
            self.db.reel_done(pk)
            if results:
                okc = sum(1 for _, t, _ in results if t)
                if results[0][0] == "—":
                    await self.notify(f"🎬 @{target} yeni reels attı ama {results[0][2]}\n{link}")
                    return
                lines = [f"✅ @{u}: {t}" if t else f"⚠️ @{u}: {err}" for u, t, err in results]
                await self.notify(
                    f"💬 @{target} yeni reels attı → {okc}/{len(results)} hesap yorum yaptı\n"
                    + "\n".join(lines) + f"\n{link}"
                )
        finally:
            self.processing.discard(pk)
