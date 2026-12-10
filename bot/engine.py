"""Takip ve yanıt motoru (tek hesap: panelden seçilen yanıt hesabı), resmi X API ile.

Girilen hesaplara sırayla bakılır (aralarında `each_gap_sec` bekleme); her hesap için sadece son bakıştan
sonraki tweetler istenir (since_id), böylece boş turlar ücretsiz/ucuz kalır.
Yeni tweet bulununca:
  bildirim (varsayılan)  Telegram'a anında bildirim gider: havuzdan seçilen yanıt hazır yazılı
                         "Yanıtla" bağlantısıyla gelir, yanıtı sen gönderirsin (yarı otomatik).
  API ile yanıt          `api_reply` açıksa bot yanıtı API ile atmayı dener; X izin vermezse (403)
                         bildirime döner. X API, bahsedilmediğin tweetlere yanıtı kısıtlayabilir.
"""
import asyncio
import logging
import os
import random
import time
from datetime import datetime, timedelta, timezone

from urllib.parse import quote

from .db import DB
from .utils import render_reply
from .accounts import Account
from .xclient import (
    AccountLocked,
    AccountSuspended,
    DuplicateTweet,
    Forbidden,
    NotFound,
    UserNotFound,
    UserUnavailable,
    LoginError,
    PaymentRequired,
    TooManyRequests,
    Unauthorized,
    explain,
)

log = logging.getLogger(__name__)

DEFAULTS = {
    "running": 1,
    "scan_each": 1,         # 1: hesaplara tek tek bak, 0: gizli liste ile tara
    "each_gap_sec": 5,      # tek tek modda iki hesap arası bekleme (sn)
    "list_gap_sec": 10,     # liste modunda iki okuma arası (sn)
    "daily_limit": 30,      # 24 saatte en fazla yanıt / bildirim
    "delay_min": 0,         # yeni tweetten sonra yanıt öncesi bekleme (sn) alt sınır (0 = anında)
    "delay_max": 0,         # üst sınır
    "min_gap_sec": 5,       # iki yanıt arası en az (sn)
    "max_age_min": 60,      # bundan eski tweete yanıt atılmaz (dk)
    "like": 0,              # (kullanılmıyor)
    "api_reply": 0,         # 1: yanıtı API ile atmayı dene, olmazsa bildirim
    "skip_replies": 1,      # hedefin başkasına yazdığı yanıtları atla
    "skip_quotes": 0,       # alıntı tweetleri atla
}
FATAL = (AccountLocked, AccountSuspended, Unauthorized, LoginError)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _fmt(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _parse(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)


def _now_str() -> str:
    return _fmt(_utcnow())


class Engine:
    """Yanıt motoru tek hesapla çalışır: panelden seçilen 'yanıt hesabı' (reply_account)."""

    def __init__(self, db: DB, manager, notify):
        self.db = db
        self.manager = manager
        self.notify = notify            # async def notify(text)
        self.scan_paused_until = 0.0     # sadece tarama molası (X okuma sınırı); yanıt atmaya devam
        self.scan_pause_reason: str | None = None
        self.last_error: str | None = None
        self.last_round: float | None = None
        self.checking = False
        self.replying: str | None = None   # şu an yanıtlanan tweet
        self.list_failed = False
        self._wake = asyncio.Event()
        self._reply_wake = asyncio.Event()
        self._limit_notified_day: str | None = None
        self._tasks: set[asyncio.Task] = set()
        manager.listeners.append(lambda acc: self.wake())

    # ---------- yardımcılar ----------
    @property
    def acc(self) -> Account | None:
        return self.manager.reply_account()

    @property
    def x(self):
        acc = self.acc
        return acc.x if acc else None

    @property
    def paused_until(self) -> float:
        acc = self.acc
        return acc.paused_until if acc else 0.0

    def setting(self, key) -> int:
        try:
            return int(self.db.get(key, DEFAULTS[key]))
        except (TypeError, ValueError):
            return DEFAULTS[key]

    def wake(self):
        self._wake.set()
        self._reply_wake.set()

    def _spawn(self, coro):
        t = asyncio.create_task(coro)
        self._tasks.add(t)
        t.add_done_callback(self._tasks.discard)
        return t

    @staticmethod
    async def _wait(event: asyncio.Event, seconds: float):
        event.clear()
        try:
            await asyncio.wait_for(event.wait(), timeout=max(0, seconds))
        except asyncio.TimeoutError:
            pass

    @property
    def ready(self) -> bool:
        acc = self.acc
        return bool(acc and acc.ready)

    def status(self) -> str:
        acc = self.acc
        if acc is None:
            return "noacc"
        st = acc.status()
        if st != "ready":
            return st
        if time.time() < self.scan_paused_until:
            return "limited"
        if not self.setting("running"):
            return "stopped"
        if self.replying:
            return "replying"
        if self.checking:
            return "checking"
        return "running"

    @property
    def pause_reason(self) -> str | None:
        acc = self.acc
        if acc and acc.paused_until > time.time():
            return acc.pause_reason
        return self.scan_pause_reason if self.scan_paused_until > time.time() else None

    async def pause(self, seconds: float, reason: str, tell=True):
        if self.acc:
            await self.acc.pause(seconds, reason, tell)

    async def rate_limited(self, e: TooManyRequests, where: str):
        if where == "tarama":
            reset = getattr(e, "rate_limit_reset", None)
            wait = max(60, (reset - time.time() + 15) if reset else 15 * 60)
            self.scan_paused_until = time.time() + wait
            self.scan_pause_reason = "X okuma sınırına takıldı (429)"
            hint = "Hesaplar arası beklemeyi artır (Ayarlar → Hesaplar arası bekleme)."
            await self.notify(f"🛑 X okuma sınırına takıldı. Tarama {max(1, int(wait / 60))} dk duracak, "
                              f"yanıt atma devam ediyor.\n{hint}")
            return
        if self.acc:
            await self.acc.rate_limited(e, where)

    async def handle_fatal(self, e: Exception):
        if self.acc:
            await self.acc.handle_fatal(e)

    # ---------- ana döngü ----------
    async def run_forever(self):
        self._spawn(self.reply_loop())
        self._spawn(self.watchdog())
        while True:
            try:
                if (self.setting("running") and self.ready and time.time() >= self.scan_paused_until
                        and self.db.targets(only_active=True)):
                    await self.check_round()
            except FATAL as e:
                await self.handle_fatal(e)
            except TooManyRequests as e:
                await self.rate_limited(e, "tarama")
            except PaymentRequired as e:
                self.scan_paused_until = time.time() + 30 * 60
                self.scan_pause_reason = "X API kredisi bitti"
                self.last_error = explain(e)
                await self.notify("💳 " + explain(e) + "\nTarama 30 dk sonra tekrar denenecek.")
            except Exception as e:  # noqa: BLE001
                log.exception("Tarama hatası")
                self.last_error = explain(e)
            scan_wait = self.scan_paused_until - time.time()
            if scan_wait > 0:
                await self._wait(self._wake, scan_wait)
            elif self.each_mode:
                await self._wait(self._wake, 1 if self.ready else 30)   # tur bitti: hemen baştan
            else:
                base = self.setting("list_gap_sec")
                await self._wait(self._wake, base + random.uniform(0, base * 0.2))

    @property
    def each_mode(self) -> bool:
        return True   # API sürümünde sadece tek tek tarama var

    async def watchdog(self):
        """Tarama uzun süre hiç bitmezse süreci kapatır; systemd 10 sn'de yeniden başlatır."""
        started = time.time()
        while True:
            await asyncio.sleep(60)
            if not (self.setting("running") and self.ready and self.db.targets(only_active=True)) \
                    or time.time() < self.scan_paused_until:
                started = time.time()
                continue
            last = max(self.last_round or 0, started)
            n = len(self.db.targets(only_active=True))
            if time.time() - last > n * (self.setting("each_gap_sec") + 60) + 30 * 60:
                log.error("Watchdog: tarama takıldı, yeniden başlatılıyor")
                await self.notify("🔁 Sistem takıldı, otomatik olarak yeniden başlatılıyor...")
                await asyncio.sleep(2)
                os._exit(1)

    # ---------- tarama ----------
    async def remove_from_list(self, user_id: str | None):
        """Eski liste modundan kalma; API sürümünde liste yok."""
        return

    async def check_round(self):
        self.checking = True
        try:
            await self._scan_each()
            self.last_round = time.time()
        finally:
            self.checking = False
        self.db.expire_pending(max(1, self.setting("max_age_min") // 60 + 1))

    def _cutoff(self) -> datetime:
        return _utcnow() - timedelta(minutes=self.setting("max_age_min"))

    async def _scan_each(self):
        """Hesaplara sırayla bakar: bir hesap, `each_gap_sec` bekle, sonraki hesap."""
        targets = sorted(self.db.targets(only_active=True), key=lambda r: r["last_checked"] or "")
        for i, t in enumerate(targets):
            if (not self.ready or not self.setting("running") or not self.each_mode
                    or time.time() < self.scan_paused_until):
                return
            if i:
                await asyncio.sleep(self.setting("each_gap_sec") + random.uniform(0, 0.8))
            t = self.db.target(t["username"])
            if not t or not t["active"]:
                continue          # bu arada silindi / kapatıldı
            try:
                if not t["user_id"]:
                    user = await self.x.user_by_name(t["username"])
                    self.db.update_target(t["username"], user_id=str(user.id), name=user.name, last_error=None)
                    t = self.db.target(t["username"])
                key = f"since.{t['username']}"
                since = self.db.get(key) or None
                tweets, newest = await self.x.user_tweets(t["user_id"], since,
                                                          exclude_replies=bool(self.setting("skip_replies")))
                for tw in tweets:
                    self._consider(tw, t)
                if newest:
                    self.db.set(key, newest)
                self.db.update_target(t["username"], last_checked=_now_str(), last_error=None)
                if self.acc:
                    self.acc.strikes = 0
            except (UserNotFound, UserUnavailable, NotFound):
                self.db.update_target(t["username"], active=0, last_error="Hesap bulunamadı / erişilemiyor")
                await self.notify(f"🚫 @{t['username']} bulunamadı, pasife alındı.")
            except (TooManyRequests, PaymentRequired, *FATAL):
                raise
            except Exception as e:  # noqa: BLE001
                log.exception("@%s taranamadı", t["username"])
                self.db.update_target(t["username"], last_checked=_now_str(), last_error=explain(e)[:200])

    def _consider(self, tw, target):
        """Tweet yanıtlanacak bir yeni tweet mi? Öyleyse kuyruğa ekler."""
        if getattr(tw, "retweeted_tweet", None) is not None:
            return
        if self.setting("skip_replies") and getattr(tw, "in_reply_to", None):
            return
        if self.setting("skip_quotes") and getattr(tw, "is_quote_status", False):
            return
        try:
            created = tw.created_at_datetime
        except Exception:  # noqa: BLE001
            return
        added = _parse(target["added_at"])
        if created <= max(added, self._cutoff()):
            return
        text = getattr(tw, "full_text", None) or getattr(tw, "text", "") or ""
        if self.db.add_tweet(str(tw.id), target["username"], text[:500], _fmt(created)):
            log.info("Yeni tweet: @%s %s", target["username"], tw.id)
            self._reply_wake.set()

    # ---------- yanıt ----------
    def pick_reply(self, exclude: set[str] = frozenset()) -> str | None:
        pool = [r["text"] for r in self.db.replies()]
        if not pool:
            return None
        recent = set(self.db.recent_reply_texts(min(8, max(0, len(pool) - 1))))
        for cands in ([p for p in pool if p not in exclude and p not in recent],
                      [p for p in pool if p not in exclude], pool):
            if cands:
                return random.choice(cands)
        return None

    async def _notify_reply(self, tid, target, text, link, note=""):
        """Yarı otomatik: yanıt hazır yazılı bağlantıyla Telegram'a bildirim."""
        intent = f"https://x.com/intent/post?in_reply_to={tid}&text={quote(text)}"
        self.db.tweet_replied(tid, "", text)
        today = self.db.reply_count_since(24)
        acc = self.acc.label if self.acc else ""
        await self.notify(f"{note}🐦 @{target} yeni tweet attı ({today}/{self.setting('daily_limit')})\n"
                          f"Hazır yanıt: “{text}”\n\n“Yanıtla”ya bas, X'te {acc} hesabıyla gönder.",
                          buttons=[("✍️ Yanıtla", intent), ("🔗 Tweeti aç", link)])

    async def reply_loop(self):
        while True:
            try:
                await self._reply_next()
            except Exception:  # noqa: BLE001
                log.exception("Yanıt döngüsü hatası")
                await asyncio.sleep(30)

    async def _reply_next(self):
        max_h = max(1, self.setting("max_age_min") // 60 + 1)
        pending = self.db.pending_tweets(max_h) if self.setting("running") else []
        if not pending or not self.ready:
            wait = max(10, self.paused_until - time.time()) if pending else 300
            await self._wait(self._reply_wake, min(wait, 300))
            return
        row = pending[0]
        tid, target = row["tweet_id"], row["target"]
        link = f"https://x.com/{target}/status/{tid}"

        age = (_utcnow() - _parse(row["created_at"])).total_seconds()
        if age > self.setting("max_age_min") * 60 + 600:
            self.db.tweet_failed(tid, "süresi geçti (bot molada / kapalıydı)")
            return

        if self.db.reply_count_since(24) >= self.setting("daily_limit"):
            self.db.tweet_failed(tid, "günlük limit doldu")
            day = time.strftime("%Y-%m-%d")
            if self._limit_notified_day != day:
                self._limit_notified_day = day
                await self.notify(f"📊 Günlük yanıt limiti ({self.setting('daily_limit')}) doldu. "
                                  f"Yeni tweetler atlanıyor.\nAtlanan: @{target} {link}")
            return

        tmpl = self.pick_reply()
        if not tmpl:
            self.db.tweet_failed(tid, "yanıt havuzu boş")
            await self.notify(f"🐦 @{target} yeni tweet attı ama yanıt havuzu boş!\n{link}")
            return

        # API ile yanıtta: yeni tweetten sonra biraz bekle, iki yanıt arasında boşluk bırak
        lo, hi = sorted((self.setting("delay_min"), self.setting("delay_max")))
        wait = (random.uniform(lo, hi) if hi else 0) - (_utcnow() - _parse(row["found_at"])).total_seconds()
        last = self.db.last_reply_at()
        if last:
            gap = self.setting("min_gap_sec")
            gap += random.uniform(0, min(20, gap * 0.3))
            wait = max(wait, gap - (_utcnow() - _parse(last)).total_seconds())
        if wait > 0 and self.setting("api_reply"):
            await asyncio.sleep(wait)
            if not self.ready or not self.setting("running"):
                return

        self.replying = tid
        try:
            t = self.db.target(target)
            name = t["name"] if t else ""
            text = render_reply(tmpl, name, target)
            if self.setting("api_reply"):
                try:
                    reply_id = await self.x.reply(tid, text)
                except Forbidden as e:
                    log.info("API yanıtına izin verilmedi, bildirime dönülüyor: %s", e)
                    await self._notify_reply(tid, target, text, link, note="⚠️ X, API ile yanıta izin vermedi.\n")
                    return
                self.db.tweet_replied(tid, reply_id, text)
                today = self.db.reply_count_since(24)
                await self.notify(f"[{self.acc.label}] 💬 @{target} tweet attı → yanıt verildi ({today}/{self.setting('daily_limit')})\n"
                                  f"“{text}”\n{link}")
            else:
                await self._notify_reply(tid, target, text, link)
            if self.acc:
                self.acc.strikes = 0
        except TooManyRequests as e:
            await self.rate_limited(e, "yanıt")
        except FATAL as e:
            await self.handle_fatal(e)
        except (NotFound, DuplicateTweet) as e:
            self.db.tweet_failed(tid, explain(e))
        except Exception as e:  # noqa: BLE001
            log.exception("Yanıt hatası")
            self.db.tweet_failed(tid, explain(e))
            await self.notify(f"⚠️ @{target} tweetine yanıt atılamadı: {explain(e)[:200]}\n{link}")
        finally:
            self.replying = None
