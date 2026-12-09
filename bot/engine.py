"""Takip ve yanıt motoru (tek X hesabı).

Tarama iki şekilde olur (panelden seçilir):
  tek tek (varsayılan)  girilen hesaplara sırayla bakılır, aralarında `each_gap_sec` (5 sn) beklenir,
                        liste bitince hemen baştan başlanır.
  liste                 hesaplar X'te gizli bir listeye eklenir, listenin akışı tek istekle okunur
                        (`list_gap_sec` saniyede bir). Hesap sayısı çoksa X sınırına daha az takılır.
Yanıt: yeni tweet bulununca (varsayılan) beklemeden, isteğe bağlı beğeni ve havuzdan seçilen yanıt
atılır. Yanıtlar arasında en az `min_gap_sec` boşluk, günlük limit vardır.
"""
import asyncio
import logging
import os
import random
import time
from datetime import datetime, timedelta, timezone

from twikit.errors import DuplicateTweet, NotFound, UserNotFound, UserUnavailable

from .db import DB
from .utils import render_reply
from .xclient import (
    LoginCancelled,
    AccountLocked,
    AccountSuspended,
    Forbidden,
    LoginError,
    TooManyRequests,
    Unauthorized,
    XAccount,
    explain,
)

log = logging.getLogger(__name__)

DEFAULTS = {
    "running": 1,
    "scan_each": 1,         # 1: hesaplara tek tek bak, 0: gizli liste ile tara
    "each_gap_sec": 5,      # tek tek modda iki hesap arası bekleme (sn)
    "list_gap_sec": 10,     # liste modunda iki okuma arası (sn)
    "daily_limit": 30,      # 24 saatte en fazla yanıt
    "delay_min": 0,         # yeni tweetten sonra yanıt öncesi bekleme (sn) alt sınır (0 = anında)
    "delay_max": 0,         # üst sınır
    "min_gap_sec": 5,       # iki yanıt arası en az (sn)
    "max_age_min": 60,      # bundan eski tweete yanıt atılmaz (dk)
    "like": 1,              # yanıttan önce beğen
    "skip_replies": 1,      # hedefin başkasına yazdığı yanıtları atla
    "skip_quotes": 0,       # alıntı tweetleri atla
}
LIST_NAME = "takip"
MAX_PAGES = 3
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
    def __init__(self, db: DB, x: XAccount, notify):
        self.db = db
        self.x = x
        self.notify = notify            # async def notify(text)
        self.paused_until = 0.0
        self.scan_paused_until = 0.0     # sadece tarama molası (X okuma sınırı); yanıt atmaya devam
        self.pause_reason: str | None = None
        self.strikes = 0
        self.last_error: str | None = None
        self.logging_in = False
        self.login_failures = 0
        self.next_login_at = 0.0
        self.last_round: float | None = None
        self.checking = False
        self.replying: str | None = None   # şu an yanıtlanan tweet
        self.list_failed = False
        self._wake = asyncio.Event()
        self._reply_wake = asyncio.Event()
        self._login_wake = asyncio.Event()
        self._limit_notified_day: str | None = None
        self._tasks: set[asyncio.Task] = set()

    # ---------- yardımcılar ----------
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
        return self.x.logged_in and time.time() >= self.paused_until

    def status(self) -> str:
        if not self.x.configured and not self.x.logged_in:
            return "noacc"
        if self.x.codes.waiting:
            return "code"
        if not self.x.logged_in:
            return "login" if self.logging_in or self.next_login_at <= time.time() else "error"
        if time.time() < max(self.paused_until, self.scan_paused_until):
            return "limited"
        if not self.setting("running"):
            return "stopped"
        if self.replying:
            return "replying"
        if self.checking:
            return "checking"
        return "running"

    async def pause(self, seconds: float, reason: str, tell=True):
        self.paused_until = max(self.paused_until, time.time() + seconds)
        self.pause_reason = reason
        if tell:
            mins = max(1, int(seconds / 60))
            await self.notify(f"🛑 {reason}\n⏳ {mins} dk mola, sonra kendiliğinden devam eder.")

    async def rate_limited(self, e: TooManyRequests, where: str):
        if where == "tarama":
            reset = getattr(e, "rate_limit_reset", None)
            wait = max(60, (reset - time.time() + 15) if reset else 15 * 60)
            self.scan_paused_until = time.time() + wait
            self.pause_reason = "X okuma sınırına takıldı (429)"
            hint = ("Hesap başına bekleme süresini artır ya da Ayarlar'dan 'Hesaplara tek tek bak'ı kapat "
                    "(tüm hesaplar tek istekle okunur)." if self.each_mode else "")
            await self.notify(f"🛑 X okuma sınırına takıldı. Tarama {max(1, int(wait / 60))} dk duracak, "
                              f"yanıt atma devam ediyor.\n{hint}")
            return
        self.strikes += 1
        reset = getattr(e, "rate_limit_reset", None)
        backoff = min(15 * 60 * 2 ** (self.strikes - 1), 4 * 3600)
        if reset and self.strikes == 1:
            wait = max(60, reset - time.time() + 30)   # X ne zaman açılacağını söyledi: ona uy
        else:
            wait = max(backoff, (reset - time.time() + 30) if reset else 0)
        await self.pause(wait, f"X istek sınırına takıldı ({where}).", tell=self.strikes >= 2 or wait > 20 * 60)

    async def handle_fatal(self, e: Exception):
        """Oturum kullanılamaz hale geldi: girişi düşür, kullanıcıya ne yapacağını söyle."""
        self.x.me = None
        self.last_error = explain(e) if not isinstance(e, LoginError) else str(e)
        self.next_login_at = time.time() + 7 * 24 * 3600   # elle Giriş'e basılana kadar deneme yok
        await self.notify(f"❌ X hesabı devre dışı kaldı.\n{self.last_error}")

    # ---------- giriş ----------
    def force_login(self):
        self.next_login_at = 0
        self.paused_until = 0
        self.strikes = 0
        self.x.me = None
        self._login_wake.set()

    async def login_loop(self):
        while True:
            if self.x.logged_in or not self.x.configured:
                await self._wait(self._login_wake, 30)
                continue
            wait = self.next_login_at - time.time()
            if wait > 0:
                await self._wait(self._login_wake, min(wait, 60))
                continue
            self.logging_in = True
            try:
                me = await self.x.login()
            except LoginCancelled:
                self.logging_in = False
                continue          # bilgiler değişti: hemen yeni bilgilerle dene
            except Exception as e:  # noqa: BLE001
                log.exception("X giriş hatası")
                self.logging_in = False
                if isinstance(e, FATAL):
                    await self.handle_fatal(e)
                    continue
                self.login_failures += 1
                minutes = min(10 * 2 ** (self.login_failures - 1), 240)
                self.next_login_at = time.time() + minutes * 60
                self.last_error = explain(e)
                await self.notify(f"❌ X'e giriş yapılamadı.\n{self.last_error}\n⏳ {minutes} dk sonra tekrar denenecek.")
                continue
            self.logging_in = False
            self.login_failures, self.last_error = 0, None
            await self.notify(f"✅ X hesabına bağlandı: @{me['username']} ({me['name']})")
            self.wake()

    # ---------- ana döngü ----------
    async def run_forever(self):
        self._spawn(self.login_loop())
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
        return bool(self.setting("scan_each")) or self.list_failed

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
    async def resolve_targets(self, limit=5):
        """user_id'si bilinmeyen hedefleri çözer, listeye ekler (tur başına birkaç tane)."""
        list_id = await self.ensure_list()
        done = 0
        for t in self.db.targets(only_active=True):
            if done >= limit:
                break
            if t["user_id"] and (t["in_list"] or not list_id):
                continue
            done += 1
            try:
                if not t["user_id"]:
                    user = await self.x.user_by_name(t["username"])
                    self.db.update_target(t["username"], user_id=str(user.id), name=user.name, last_error=None)
                    t = self.db.target(t["username"])
                if list_id and not t["in_list"]:
                    await self.x.add_list_member(list_id, t["user_id"])
                    self.db.update_target(t["username"], in_list=1)
                await asyncio.sleep(random.uniform(2, 4))
            except (UserNotFound, UserUnavailable, NotFound):
                self.db.update_target(t["username"], active=0, last_error="Hesap bulunamadı / erişilemiyor")
                await self.notify(f"🚫 @{t['username']} bulunamadı, pasife alındı.")
            except (TooManyRequests, *FATAL):
                raise
            except Exception as e:  # noqa: BLE001
                log.exception("@%s çözülemedi", t["username"])
                self.db.update_target(t["username"], last_error=explain(e)[:200])

    async def ensure_list(self) -> str | None:
        if self.list_failed:
            return None
        list_id = self.db.get("list_id")
        owner = self.db.get("list_owner")
        if list_id and owner == self.x.me["id"]:
            return list_id
        try:
            list_id = await self.x.create_private_list(LIST_NAME)
        except (TooManyRequests, *FATAL):
            raise
        except Exception as e:  # noqa: BLE001
            log.exception("Liste oluşturulamadı")
            self.list_failed = True
            await self.notify(f"ℹ️ X'te gizli liste oluşturulamadı ({explain(e)[:120]}). "
                              "Hesaplar tek tek taranacak (biraz daha yavaş).")
            return None
        self.db.set("list_id", list_id)
        self.db.set("list_owner", self.x.me["id"])
        self.db.reset_in_list()
        log.info("Gizli takip listesi oluşturuldu: %s", list_id)
        return list_id

    async def remove_from_list(self, user_id: str | None):
        list_id = self.db.get("list_id")
        if not (list_id and user_id and self.ready):
            return
        try:
            await self.x.remove_list_member(list_id, user_id)
        except Exception:  # noqa: BLE001
            log.warning("Listeden çıkarılamadı: %s", user_id)

    async def check_round(self):
        self.checking = True
        try:
            if self.each_mode:
                await self._scan_each()
                self.last_round = time.time()
                return
            await self.resolve_targets()
            targets = {t["user_id"]: t for t in self.db.targets(only_active=True) if t["user_id"]}
            if not targets:
                return
            list_id = self.db.get("list_id")
            if not list_id:
                return
            try:
                await self._scan_list(list_id, targets)
            except NotFound:
                # liste X'te silinmiş: bir sonraki turda yeniden kurulur
                self.db.delete("list_id")
                return
            self.last_round = time.time()
            self.strikes = 0
        finally:
            self.checking = False
        self.db.expire_pending(max(1, self.setting("max_age_min") // 60 + 1))

    def _cutoff(self) -> datetime:
        return _utcnow() - timedelta(minutes=self.setting("max_age_min"))

    async def _scan_list(self, list_id, targets):
        cutoff = self._cutoff()
        if self.last_round:
            cutoff = max(cutoff, datetime.fromtimestamp(self.last_round - 300, timezone.utc))
        cursor = None
        for _ in range(MAX_PAGES):
            page = await self.x.list_tweets(list_id, count=40, cursor=cursor)
            tweets = list(page)
            for tw in tweets:
                uid = str(getattr(tw.user, "id", "") or "")
                if uid in targets:
                    self._consider(tw, targets[uid])
            now = _now_str()
            for t in targets.values():
                self.db.update_target(t["username"], last_checked=now)
            dated = [tw.created_at_datetime for tw in tweets if getattr(tw, "created_at", None)]
            cursor = getattr(page, "next_cursor", None)
            if not dated or min(dated) < cutoff or not cursor:
                break
            await asyncio.sleep(random.uniform(2, 4))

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
                for tw in await self.x.user_tweets(t["user_id"]):
                    self._consider(tw, t)
                self.db.update_target(t["username"], last_checked=_now_str(), last_error=None)
                self.strikes = 0
            except (UserNotFound, UserUnavailable, NotFound):
                self.db.update_target(t["username"], active=0, last_error="Hesap bulunamadı / erişilemiyor")
                await self.notify(f"🚫 @{t['username']} bulunamadı, pasife alındı.")
            except (TooManyRequests, *FATAL):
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

        # İnsan gibi: yeni tweetten sonra biraz bekle, iki yanıt arasında boşluk bırak
        lo, hi = sorted((self.setting("delay_min"), self.setting("delay_max")))
        wait = (random.uniform(lo, hi) if hi else 0) - (_utcnow() - _parse(row["found_at"])).total_seconds()
        last = self.db.last_reply_at()
        if last:
            gap = self.setting("min_gap_sec")
            gap += random.uniform(0, min(20, gap * 0.3))
            wait = max(wait, gap - (_utcnow() - _parse(last)).total_seconds())
        if wait > 0:
            await asyncio.sleep(wait)
            if not self.ready or not self.setting("running"):
                return

        self.replying = tid
        try:
            if self.setting("like"):
                try:
                    await self.x.like(tid)
                    await asyncio.sleep(random.uniform(3, 8))
                except (TooManyRequests, *FATAL):
                    raise
                except Exception as e:  # noqa: BLE001
                    log.warning("Beğenilemedi %s: %s", tid, e)
            t = self.db.target(target)
            name = t["name"] if t else ""
            tried: set[str] = set()
            for _ in range(3):
                tried.add(tmpl)
                text = render_reply(tmpl, name, target)
                try:
                    reply_id = await self.x.reply(tid, text)
                    break
                except DuplicateTweet:
                    tmpl = self.pick_reply(tried)
                    if not tmpl or tmpl in tried:
                        raise
            else:
                raise RuntimeError("yanıt gönderilemedi")
            self.db.tweet_replied(tid, reply_id, text)
            self.strikes = 0
            today = self.db.reply_count_since(24)
            await self.notify(f"💬 @{target} tweet attı → yanıt verildi ({today}/{self.setting('daily_limit')})\n"
                              f"“{text}”\n{link}")
        except TooManyRequests as e:
            await self.rate_limited(e, "yanıt")
        except FATAL as e:
            await self.handle_fatal(e)
        except Forbidden as e:
            msg = explain(e)
            if "226" in str(e):
                self.db.tweet_failed(tid, msg)
                await self.pause(6 * 3600, msg + " Yanıt havuzuna daha çok ve farklı yanıt ekle, günlük limiti düşür.")
            else:
                self.db.tweet_failed(tid, msg)
                await self.notify(f"⚠️ @{target} tweetine yanıt atılamadı (yanıtlar kısıtlı ya da tweet gizli).\n{link}")
        except (NotFound, DuplicateTweet) as e:
            self.db.tweet_failed(tid, explain(e))
        except Exception as e:  # noqa: BLE001
            log.exception("Yanıt hatası")
            self.db.tweet_failed(tid, explain(e))
            await self.notify(f"⚠️ @{target} tweetine yanıt atılamadı: {explain(e)[:200]}\n{link}")
        finally:
            self.replying = None
