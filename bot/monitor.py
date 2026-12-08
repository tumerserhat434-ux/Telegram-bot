"""Çok hesaplı takip & yorum motoru.

- Hedef listesi tek: tüm Instagram hesapları aynı listeyle çalışır.
- Kontrol: her turda hedefler hazır hesaplara bölünür ve hesaplar PARALEL kontrol eder
  (yeni reels'i bir hesabın görmesi yeterli).
- Yorum: yeni reels bulununca tüm hazır hesaplar sırayla, aralarında `gap_sec` saniye
  boşlukla, her biri FARKLI bir yorumla yorum atar.
"""
import asyncio
import logging
import os
import random
import time
from datetime import datetime, timedelta, timezone
from typing import Callable

from instagrapi.exceptions import BadPassword, ChallengeRequired, FeedbackRequired, PleaseWaitFewMinutes, UserNotFound

from .db import DB

log = logging.getLogger(__name__)

DEFAULTS = {
    "interval_min": 2,     # tur arası (dakika)
    "gap_sec": 15,         # aynı reels'e hesaplar arası yorum boşluğu (sn)
    "daily_limit": 40,     # hesap başına 24 saatte en fazla yorum
    "check_delay": 4,      # bir hesabın iki hedef kontrolü arası (sn)
    "running": 1,
}
LIMIT_PAUSE = 60 * 60      # Instagram kısıtlarsa hesap bu kadar dinlenir
MAX_AGE = timedelta(hours=24)  # bundan eski reels'e asla yorum atılmaz
CALL_TIMEOUT = 150         # tek bir Instagram işlemi en fazla (sn)
ROUND_TIMEOUT = 15 * 60    # bir tarama turu en fazla (sn)
MAX_NEW_AT_ONCE = 3        # bir hedefte aynı anda bundan fazla "yeni" reels = anormallik


def _utc(dt: datetime) -> datetime:
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt


def _now_str() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def _limited(e: Exception) -> bool:
    return isinstance(e, (PleaseWaitFewMinutes, FeedbackRequired)) or "429" in str(e)


class Worker:
    """Havuzdaki tek bir Instagram hesabı ve çalışma durumu."""

    def __init__(self, row, insta):
        self.username = row["username"]
        self.active = bool(row["active"])
        self.proxy = row["proxy"] or ""
        self.fingerprint = (row["password"], row["proxy"], row["sessionid"])
        self.insta = insta
        self.lock = asyncio.Lock()          # instagrapi istemcisi aynı anda tek iş yapsın
        self.paused_until = 0.0
        self.login_failures = 0
        self.next_login_at = 0.0
        self.logging_in = False
        self.last_error: str | None = None
        self.login_task: asyncio.Task | None = None
        self.login_wake = asyncio.Event()

    @property
    def ready(self) -> bool:
        return self.active and self.insta.logged_in and time.time() >= self.paused_until

    def status(self) -> str:
        if not self.active:
            return "off"
        if self.insta.codes.waiting:
            return "code"
        if self.insta.logged_in:
            return "limited" if time.time() < self.paused_until else "ready"
        return "login" if self.logging_in or self.next_login_at <= time.time() else "error"

    async def call(self, fn, *args, timeout: float | None = None):
        timeout = timeout or CALL_TIMEOUT
        async with self.lock:
            try:
                return await asyncio.wait_for(asyncio.to_thread(fn, *args), timeout)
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

    def ready_workers(self) -> list[Worker]:
        return [w for w in self.workers.values() if w.ready]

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

    def _drop(self, username):
        w = self.workers.pop(username, None)
        if w and w.login_task:
            w.login_task.cancel()

    def ensure_logins(self):
        for w in self.workers.values():
            if w.active and not w.insta.logged_in and not (w.login_task and not w.login_task.done()):
                w.login_task = self._spawn(self._login_loop(w))

    def force_login(self, username: str | None = None):
        for w in self.workers.values():
            if username in (None, w.username) and w.active:
                w.insta.logged_in = False
                w.next_login_at = 0
                w.paused_until = 0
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

    async def _login_loop(self, w: Worker):
        while w.active and not w.insta.logged_in and self.workers.get(w.username) is w:
            wait = w.next_login_at - time.time()
            if wait > 0:
                w.login_wake.clear()
                try:
                    await asyncio.wait_for(w.login_wake.wait(), timeout=wait)
                except asyncio.TimeoutError:
                    pass
                continue
            w.logging_in = True
            try:
                ok = await w.call(w.insta.login, timeout=10 * 60)
                err = None
            except Exception as e:  # noqa: BLE001
                log.exception("@%s giriş hatası", w.username)
                ok, err = False, e
            finally:
                w.logging_in = False
            if ok:
                w.login_failures, w.last_error = 0, None
                await self.notify(f"✅ @{w.username} Instagram'a bağlandı.")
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
            await self.notify(f"❌ @{w.username} giriş yapamadı.\n{reason}\n{wait_text}")

    # ---------- ana döngü ----------
    async def watchdog(self):
        """Her şeye rağmen döngü takılırsa süreci kapatır; systemd botu 10 sn'de yeniden başlatır."""
        started = time.time()
        while True:
            await asyncio.sleep(60)
            if not self.setting("running") or not self.ready_workers() or not self.db.accounts(only_active=True):
                continue
            last = self.last_round or started
            limit = self.setting("interval_min") * 60 + ROUND_TIMEOUT + 10 * 60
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
        ready = self.ready_workers()
        targets = list(self.db.accounts(only_active=True))
        if not ready or not targets:
            return
        random.shuffle(ready)
        random.shuffle(targets)
        buckets: dict[str, list] = {w.username: [] for w in ready}
        for i, t in enumerate(targets):
            buckets[ready[i % len(ready)].username].append(t)
        self.checking = True
        try:
            await asyncio.wait_for(
                asyncio.gather(*(self._check_bucket(w, buckets[w.username]) for w in ready)),
                ROUND_TIMEOUT,
            )
        except asyncio.TimeoutError:
            log.warning("Tarama turu %d sn'de bitmedi, yarıda kesildi", ROUND_TIMEOUT)
        finally:
            self.checking = False
        self.last_round = time.time()

    async def _check_bucket(self, w: Worker, targets):
        for i, acc in enumerate(targets):
            if not w.ready:
                return
            if i:
                await asyncio.sleep(self.setting("check_delay") + random.uniform(0, 2))
            username = acc["username"]
            try:
                await self.check_target(w, acc)
                self.db.update_account(username, last_checked=_now_str(), last_error=None)
            except UserNotFound:
                self.db.update_account(username, active=0, last_checked=_now_str(), last_error="Hesap bulunamadı")
                await self.notify(f"🚫 @{username} bulunamadı, pasife alındı.")
            except Exception as e:  # noqa: BLE001
                if _limited(e):
                    w.paused_until = time.time() + LIMIT_PAUSE
                    w.last_error = "Instagram kısıtladı, 1 saat mola"
                    await self.notify(f"🛑 @{w.username} Instagram tarafından kısıtlandı, 1 saat dinlenecek. "
                                      "Diğer hesaplar devam ediyor.")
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
            workers = [w for w in self.workers.values() if w.active and not self.db.has_commented(pk, w.username)]
            random.shuffle(workers)
            limit = self.setting("daily_limit")
            results: list[tuple[str, str | None, str | None]] = []
            first = True
            for w in workers:
                if not w.ready:
                    results.append((w.username, None, "bağlı değil / molada"))
                    continue
                if self.db.comment_count_since(24, w.username) >= limit:
                    results.append((w.username, None, "günlük limit doldu"))
                    continue
                await asyncio.sleep(random.uniform(2, 5) if first else self.setting("gap_sec") + random.uniform(0, 3))
                first = False
                text = self.pick_comment(pool, used, self.db.last_comment_of(w.username))
                try:
                    await w.call(w.insta.comment, reel["media_id"], text)
                    self.db.log_comment(pk, target, code, text, w.username)
                    used.add(text)
                    results.append((w.username, text, None))
                except Exception as e:  # noqa: BLE001
                    if _limited(e):
                        w.paused_until = time.time() + LIMIT_PAUSE
                        w.last_error = "Instagram kısıtladı, 1 saat mola"
                        results.append((w.username, None, "Instagram kısıtladı (1 saat mola)"))
                    else:
                        log.exception("@%s yorum hatası", w.username)
                        results.append((w.username, None, f"{type(e).__name__}: {e}"[:120]))
            self.db.reel_done(pk)
            if results:
                okc = sum(1 for _, t, _ in results if t)
                lines = [f"✅ @{u}: {t}" if t else f"⚠️ @{u}: {err}" for u, t, err in results]
                await self.notify(
                    f"💬 @{target} yeni reels attı → {okc}/{len(results)} hesap yorum yaptı\n"
                    + "\n".join(lines) + f"\n{link}"
                )
        finally:
            self.processing.discard(pk)
