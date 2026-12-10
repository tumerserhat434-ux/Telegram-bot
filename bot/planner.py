"""Planlı tweet paylaşımı: sıradaki tweetleri en iyi saatlere yerleştirir, zamanı gelince atar,
paylaşılan tweetlerin istatistiklerini ölçüp saat analizini besler."""
import asyncio
import logging
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path

from .xclient import PaymentRequired, TooManyRequests

from .analysis import CHECKPOINTS, Model
from .utils import TZ, local
from .accounts import FATAL
from .xclient import explain

log = logging.getLogger(__name__)

DEFAULTS = {
    "post_running": 1,     # otomatik paylaşım açık
    "posts_per_day": 4,    # günde kaç tweet
    "quiet_start": 1,      # bu saatler arasında tweet atılmaz (gece)
    "quiet_end": 8,
    "post_gap_h": 2,       # iki tweet arası en az (saat)
}
LOCK_AHEAD = 20 * 60       # 20 dk içinde atılacak tweetin saati artık değişmez
MAX_IMAGES = 4


def fmt_when(ts: float) -> str:
    t = local(ts)
    today = datetime.now(TZ).date()
    day = {0: "Bugün", 1: "Yarın"}.get((t.date() - today).days, t.strftime("%d.%m"))
    return f"{day} {t:%H:%M}"


class Planner:
    def __init__(self, db, manager, media_dir: Path, notify):
        self.db = db
        self.manager = manager
        self.media_dir = media_dir
        self.notify = notify
        media_dir.mkdir(parents=True, exist_ok=True)
        self.posting: int | None = None
        self._wake = asyncio.Event()
        self._last_plan = 0.0
        manager.listeners.append(lambda acc: self._wake.set())

    def setting(self, key) -> int:
        try:
            return int(self.db.get(key, DEFAULTS[key]))
        except (TypeError, ValueError):
            return DEFAULTS[key]

    def wake(self):
        """Sıra/ayar değişti: planı hemen yenile, döngüyü uyandır."""
        try:
            self.replan()
            self._last_plan = time.time()
        except Exception:  # noqa: BLE001
            log.exception("Plan yenilenemedi")
            self._last_plan = 0
        self._wake.set()

    # ---------- medya ----------
    def save_image(self, data: bytes, ext: str = "jpg") -> str:
        name = f"{uuid.uuid4().hex}.{ext.lower().lstrip('.') or 'jpg'}"
        (self.media_dir / name).write_bytes(data)
        return name

    def delete_images(self, names: str):
        for n in filter(None, (names or "").split(",")):
            (self.media_dir / Path(n).name).unlink(missing_ok=True)

    def remove(self, pid: int) -> bool:
        row = self.db.delete_post(pid)
        if row:
            self.delete_images(row["images"])
            self.wake()
        return bool(row)

    # ---------- plan ----------
    def model(self, account_id) -> Model:
        return Model(self.db.posted_posts(account_id=account_id), self.db.all_metrics())

    def replan(self):
        for acc in self.manager.all():
            self.replan_account(acc.id)

    def replan_account(self, aid: int):
        """Her hesabın sırası ayrı planlanır (günlük sayı, aralık ve saat analizi hesap başına)."""
        now = time.time()
        queue = [p for p in self.db.queued_posts(aid) if p["status"] == "queued"]
        fixed, auto = [], []
        for p in queue:
            if p["manual_at"]:
                if p["scheduled_at"] != p["manual_at"]:
                    self.db.update_post(p["id"], scheduled_at=p["manual_at"], explore=0)
                fixed.append(p["manual_at"])
            elif p["scheduled_at"] and now < p["scheduled_at"] <= now + LOCK_AHEAD:
                fixed.append(p["scheduled_at"])          # yakında atılacak: dokunma
            else:
                auto.append(p)
        if not auto:
            return
        model = self.model(aid)
        ppd = self.setting("posts_per_day")
        gap = self.setting("post_gap_h")
        quiet = (self.setting("quiet_start"), self.setting("quiet_end"))
        posted = [p["posted_at"] for p in self.db.posted_posts(200, aid) if p["posted_at"] and p["posted_at"] > now - 2 * 86400]
        taken_ts = posted + fixed
        assigned: list[tuple[int, float, bool]] = []
        day = datetime.now(TZ).date()
        for _ in range(120):
            if len(assigned) == len(auto):
                break
            start = datetime(day.year, day.month, day.day, tzinfo=TZ).timestamp()
            end = start + 86400
            used = sum(1 for t in taken_ts if start <= t < end)
            n = min(ppd - used, len(auto) - len(assigned))
            if n > 0:
                taken = [local(t) for t in taken_ts if start - 86400 <= t <= end + 86400]
                for slot in model.pick_times(day, n, not_before=datetime.now(TZ) + timedelta(minutes=3),
                                             taken=taken, min_gap=gap, quiet=quiet):
                    ts = slot["at"].timestamp()
                    assigned.append((auto[len(assigned)]["id"], ts, slot["explore"]))
                    taken_ts.append(ts)
            day += timedelta(days=1)
        # sıradaki tweet en erken saate gelsin
        times = sorted((ts, ex) for _, ts, ex in assigned)
        for (pid, _, _), (ts, ex) in zip(assigned, times):
            self.db.update_post(pid, scheduled_at=ts, explore=int(ex))

    # ---------- döngüler ----------
    async def run_forever(self):
        asyncio.create_task(self.metrics_loop())
        while True:
            try:
                if time.time() - self._last_plan > 600:
                    self.replan()
                    self._last_plan = time.time()
                await self._post_due()
            except Exception:  # noqa: BLE001
                log.exception("Planlayıcı hatası")
            self._wake.clear()
            try:
                await asyncio.wait_for(self._wake.wait(), 20)
            except asyncio.TimeoutError:
                pass

    async def _post_due(self):
        if not self.setting("post_running"):
            return
        now = time.time()
        due = [p for p in self.db.queued_posts() if p["status"] == "queued" and p["scheduled_at"] and p["scheduled_at"] <= now
               and (acc := self.manager.get(p["account_id"])) is not None and acc.ready]
        if not due:
            return
        p = min(due, key=lambda r: r["scheduled_at"])
        if not p["manual_at"] and now - p["scheduled_at"] > 3600:
            # bot kapalı/molada kaldı, saat kaçtı: yeni saat bul
            self.db.update_post(p["id"], scheduled_at=None)
            self.wake()
            return
        await self.post(p)

    async def post(self, p):
        pid = p["id"]
        acc = self.manager.get(p["account_id"])
        if acc is None or not acc.x.logged_in:
            return
        self.posting = pid
        self.db.update_post(pid, status="posting")
        text = (p["text"] or "").strip()
        if p["link"]:
            text = (text + "\n" + p["link"]).strip()
        try:
            images = [(self.media_dir / Path(n).name).read_bytes() for n in filter(None, p["images"].split(","))]
            tid = await acc.x.post_tweet(text, images)
            now = time.time()
            self.db.update_post(pid, status="posted", posted_at=now, tweet_id=tid, error=None)
            link = f"https://x.com/{acc.x.me['username']}/status/{tid}" if tid else ""
            await acc.notify(f"📤 Planlı tweet atıldı{' 🧪 (deneme saati)' if p['explore'] else ''}\n“{text[:200]}”\n{link}")
        except TooManyRequests as e:
            self.db.update_post(pid, status="queued", scheduled_at=time.time() + 15 * 60)
            await acc.rate_limited(e, "tweet")
        except FATAL as e:
            self.db.update_post(pid, status="queued", scheduled_at=time.time() + 15 * 60)
            await acc.handle_fatal(e)
        except PaymentRequired as e:
            self.db.update_post(pid, status="queued", scheduled_at=time.time() + 60 * 60)
            await acc.notify("💳 " + explain(e) + "\nTweet 1 saat sonra tekrar denenecek.")
        except Exception as e:  # noqa: BLE001
            log.exception("Tweet atılamadı")
            msg = explain(e)
            self.db.update_post(pid, status="failed", error=msg[:300])
            await acc.notify(f"⚠️ Planlı tweet atılamadı: {msg[:200]}\n“{text[:120]}”\nPanelden tekrar sıraya alabilirsin.")
        finally:
            self.posting = None
            self.wake()

    async def metrics_loop(self):
        while True:
            await asyncio.sleep(5 * 60)
            now = time.time()
            for p in self.db.posted_posts(300):
                acc = self.manager.get(p["account_id"])
                if not p["tweet_id"] or not p["posted_at"] or now - p["posted_at"] > 55 * 3600 or not (acc and acc.ready):
                    continue
                have = self.db.metrics_of(p["id"])
                for cp in CHECKPOINTS:
                    due = p["posted_at"] + cp * 3600
                    if cp in have or now < due or now > due + 6 * 3600:
                        continue
                    try:
                        m = await acc.x.tweet_metrics(p["tweet_id"])
                    except TooManyRequests:
                        break
                    except Exception as e:  # noqa: BLE001
                        log.warning("İstatistik okunamadı %s: %s", p["tweet_id"], e)
                        break
                    self.db.save_metrics(p["id"], cp, m)
                    if cp == 24:
                        await acc.notify(f"📊 24 saat sonucu: 👁 {m['views']} · ❤️ {m['likes']} · 💬 {m['replies']} · "
                                          f"🔁 {m['retweets']}\n“{(p['text'] or '')[:80]}”")
                    await asyncio.sleep(3)
                    break
