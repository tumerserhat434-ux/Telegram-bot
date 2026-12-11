"""Zamanlayıcı motoru: giriş, paylaşım planı, otomatik paylaşım, istatistik toplama.

Bütün Instagram işlemleri tek kilitle sırayla yapılır: hesaplar aynı anda
işlem yapmaz, aynı IP'den iki hesap aynı dakikada paylaşım atmaz.
"""
import asyncio
import json
import logging
import random
import time
from datetime import timedelta
from pathlib import Path

from . import effects
from .analysis import CHECKPOINTS, Model
from .insta import Insta, explain
from .utils import fmt_time, local

log = logging.getLogger(__name__)

TICK = 30                 # saniye
LOCK_AHEAD = 30 * 60      # 30 dk içindeki planlar sabit kalır
ACCOUNT_SPACING = 25 * 60  # iki farklı hesabın paylaşımı arasında en az
MAX_TRIES = 3


class Worker:
    def __init__(self, insta: Insta):
        self.insta = insta
        self.username = insta.username
        self.logging_in = False
        self.last_error = ""
        self.next_login_at = 0.0
        self.fail_count = 0
        self.blocked = False  # şifre yanlış gibi kullanıcı müdahalesi gereken durum

    @property
    def ready(self):
        return self.insta.logged_in

    def status(self) -> str:
        if self.insta.codes.waiting:
            return "code"
        if self.logging_in:
            return "login"
        if self.ready:
            return "ready"
        return "error" if self.last_error else "wait"


class Engine:
    def __init__(self, db, vault, data_dir: Path, send):
        self.db = db
        self.vault = vault
        self.data_dir = data_dir
        self.sessions = data_dir / "sessions"
        self.media = data_dir / "media"   # web.py ile aynı klasör
        self._send = send          # async def send(text)
        self.loop: asyncio.AbstractEventLoop | None = None
        self.workers: dict[str, Worker] = {}
        self.ig_lock = asyncio.Lock()
        self._wake = asyncio.Event()
        self.model: Model | None = None
        self.last_ig_post = 0.0
        self.busy = ""  # panelde gösterilen o anki işlem
        self._late_notified: set[int] = set()
        self._dirty = True
        self._trend = {"at": 0.0, "tracks": []}
        self._fx_task: asyncio.Task | None = None
        self._fx_locks: dict[int, asyncio.Lock] = {}

    # ---------- yardımcılar ----------
    def notify(self, text: str):
        """Thread içinden de çağrılabilir."""
        if self.loop:
            asyncio.run_coroutine_threadsafe(self._send(text), self.loop)

    def wake(self):
        """Planı yenilet ve döngüyü hemen çalıştır."""
        self._dirty = True
        if self.loop:
            self.loop.call_soon_threadsafe(self._wake.set)

    def proxy(self) -> str:
        return self.db.get("proxy") or ""

    def sync(self):
        """Veritabanındaki hesaplarla worker listesini eşitler."""
        rows = {r["username"]: r for r in self.db.accounts()}
        for u in list(self.workers):
            if u not in rows:
                self.workers.pop(u)
        for u, r in rows.items():
            if u not in self.workers:
                insta = Insta(u, self.vault.dec(r["password"]), self.sessions / f"{u}.json",
                              self.notify, self.proxy(),
                              sessionid=self.vault.dec(r["sessionid"]) if r["sessionid"] else "")
                self.workers[u] = Worker(insta)
        self.wake()

    def reload_password(self, u):
        w, r = self.workers.get(u), self.db.account(u)
        if w and r:
            w.insta.password = self.vault.dec(r["password"])
            sid = self.vault.dec(r["sessionid"]) if r["sessionid"] else ""
            if sid != w.insta.sessionid:
                w.insta.sessionid, w.insta.sessionid_new = sid, bool(sid)
            w.blocked = False
            w.fail_count = 0
            w.next_login_at = 0
            w.last_error = ""

    def apply_proxy(self):
        p = self.proxy()
        for w in self.workers.values():
            w.insta.set_proxy(p)

    def provide_code(self, u, code) -> bool:
        w = self.workers.get(u)
        return bool(w and w.insta.codes.provide(code))

    def waiting_codes(self):
        return [u for u, w in self.workers.items() if w.insta.codes.waiting]

    async def ig(self, label: str, fn, *args, **kwargs):
        """Instagram işlemini sırayla (kilitle) ve ayrı thread'de çalıştırır."""
        async with self.ig_lock:
            self.busy = label
            try:
                return await asyncio.to_thread(fn, *args, **kwargs)
            finally:
                self.busy = ""

    # ---------- giriş ----------
    async def login(self, u, force=False):
        w = self.workers.get(u)
        if not w or w.logging_in:
            return
        if force:
            w.blocked = False
            w.fail_count = 0
        w.logging_in = True
        try:
            ok = await self.ig(f"@{u} giriş yapıyor", w.insta.login)
            if ok:
                w.last_error, w.fail_count = "", 0
                self.notify(f"✅ @{u} giriş yaptı.")
                await self.refresh_profile(u, quiet=True)
            else:
                w.last_error = "Doğrulama kodu girilmedi"
                w.next_login_at = time.time() + 1800
        except Exception as e:  # noqa: BLE001
            msg = explain(e)
            w.last_error = msg
            w.fail_count += 1
            if "Şifre yanlış" in msg or "doğrulama istiyor" in msg or "essionid" in msg or "askıya" in msg:
                w.blocked = True
            w.next_login_at = time.time() + min(6 * 3600, 1800 * 2 ** (w.fail_count - 1))
            log.warning("@%s giriş hatası: %s", u, e)
            self.notify(f"❌ @{u} giriş yapamadı: {msg}")
        finally:
            w.logging_in = False

    async def refresh_profile(self, u, quiet=False):
        w = self.workers.get(u)
        if not w or not w.ready:
            return None
        try:
            info = await self.ig(f"@{u} profil okunuyor", w.insta.profile)
            self.db.update_account(u, info=json.dumps(info))
            return info
        except Exception as e:  # noqa: BLE001
            if not quiet:
                raise
            log.warning("@%s profil okunamadı: %s", u, e)
            return None

    # ---------- plan ----------
    def per_day(self, u, day) -> int:
        first = self.db.first_post_at(u)
        if not first:
            return self.db.get("per_day_start")
        days = (day - local(first).date()).days
        return self.db.get("per_day_start") if days < self.db.get("ramp_days") else self.db.get("per_day_after")

    def rebuild_model(self):
        self.model = Model(self.db.posted(limit=5000), self.db.all_metrics())

    def plan(self):
        """Sıradaki bütün videolara paylaşım zamanı atar."""
        self.rebuild_model()
        now = time.time()
        min_gap = self.db.get("min_gap_hours")
        quiet = (self.db.get("quiet_start"), self.db.get("quiet_end"))
        global_times: list[float] = []  # tüm hesapların planlı zamanları (aralık için)

        accounts = [a for a in self.db.accounts() if a["active"]]
        # Önce sabit (yakın veya elle belirlenmiş) olanları topla
        fixed: dict[str, list] = {}
        movable: dict[str, list] = {}
        for a in accounts:
            u = a["username"]
            fixed[u], movable[u] = [], []
            for p in self.db.queue(u):
                if p["status"] != "queued":
                    continue
                pinned = p["slot_hour"] == -1
                # Yakında atılacaklar sabit; 15 dk'dan fazla gecikmiş olan (hesap girişte
                # takıldıysa) yeni bir iyi saate taşınır
                near = p["planned_at"] and -15 * 60 < p["planned_at"] - now < LOCK_AHEAD
                (fixed if (pinned or near) else movable)[u].append(p)
                if pinned or near:
                    global_times.append(p["planned_at"])

        for a in accounts:
            u = a["username"]
            queue = movable[u]
            if not queue:
                continue
            start = max(now + 10 * 60, a["start_at"] or 0)
            start_dt = local(start)
            day = start_dt.date()
            taken_by_day: dict = {}
            day_start_ts = start_dt.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
            for p in self.db.posted_since(u, day_start_ts - 86400):
                taken_by_day.setdefault(local(p["posted_at"]).date(), []).append(local(p["posted_at"]))
            for p in fixed[u]:
                taken_by_day.setdefault(local(p["planned_at"]).date(), []).append(local(p["planned_at"]))

            i = 0
            for _ in range(60):  # en fazla 60 gün ileri
                if i >= len(queue):
                    break
                taken = taken_by_day.get(day, [])
                near_days = (taken_by_day.get(day - timedelta(days=1), []) + taken
                             + taken_by_day.get(day + timedelta(days=1), []))
                n = min(self.per_day(u, day) - len(taken), len(queue) - i)
                slots = self.model.pick_hours(u, day, n, not_before=start_dt, taken=near_days,
                                              min_gap=min_gap, quiet=quiet) if n > 0 else []
                for s in slots:
                    ts = s["at"].timestamp()
                    # Başka hesabın paylaşımına çok yakınsa biraz öne al
                    for _ in range(6):
                        if all(abs(ts - g) >= ACCOUNT_SPACING for g in global_times):
                            break
                        ts -= ACCOUNT_SPACING
                    ts = max(ts, now + 5 * 60)
                    global_times.append(ts)
                    taken_by_day.setdefault(day, []).append(local(ts))
                    p = queue[i]
                    self.db.update_post(p["id"], planned_at=ts, slot_hour=s["hour"], explore=int(s["explore"]))
                    i += 1
                day = day + timedelta(days=1)

    # ---------- paylaşım ----------
    async def publish(self, p) -> bool:
        u = p["username"]
        w = self.workers.get(u)
        if not w or not w.ready:
            return False
        self.db.update_post(p["id"], status="posting")
        caption = p["caption"] or ""
        thumb = Path(p["thumb"]) if p["thumb"] else None
        try:
            video = await self.prepare_effects(p)
        except Exception as e:  # noqa: BLE001
            msg = f"Efekt/filigran uygulanamadı: {e}"
            log.warning("@%s %s", u, msg)
            self.db.update_post(p["id"], status="failed", error=msg)
            self.notify(f"❌ @{u} {msg}\nPanelden efekti değiştirip tekrar deneyebilirsin.")
            return False
        if p["cover"] and Path(p["cover"]).exists():
            thumb = Path(p["cover"])  # kullanıcının seçtiği kapak her zaman öncelikli
        elif video != Path(p["video"]) and thumb:
            fx_thumb = video.with_suffix(".jpg")
            try:
                from .media import make_thumb
                await asyncio.to_thread(make_thumb, video, 1.0)
                thumb = fx_thumb if fx_thumb.exists() else thumb
            except Exception:  # noqa: BLE001
                pass
        track, music_note = None, ""
        try:
            track = await self.track_for(p)
        except Exception as e:  # noqa: BLE001
            log.warning("@%s müzik seçilemedi: %s", u, e)
            music_note = "\n🎵 Müzik bulunamadı, müziksiz paylaşıldı."
        upload_path, extra = video, None
        if track:
            try:
                upload_path, extra = await self.ig(f"@{u} videoya müzik ekliyor", w.insta.prepare_music,
                                                   video, track, (p["orig_volume"] or 0) / 100, video.parent)
                music_note = f"\n🎵 {track.get('display_artist', '')} - {track.get('title', '')}"
            except Exception as e:  # noqa: BLE001  (henüz Instagram'a hiçbir şey gönderilmedi)
                log.warning("@%s müzik eklenemedi: %s", u, e)
                track, music_note = None, "\n🎵 Müzik eklenemedi, müziksiz paylaşıldı."
        try:
            media = await self.ig(f"@{u} reels paylaşıyor", w.insta.upload_reel, upload_path, caption, thumb, extra)
        except Exception as e:  # noqa: BLE001
            if upload_path != video:
                upload_path.unlink(missing_ok=True)
            msg = explain(e)
            tries = (p["tries"] or 0) + 1
            log.warning("@%s paylaşım hatası: %s", u, e)
            if "Oturum düştü" in msg or "doğrulama" in msg:
                w.insta.logged_in = False
                w.last_error = msg
            if tries < MAX_TRIES:
                self.db.update_post(p["id"], status="queued", tries=tries, error=msg,
                                    planned_at=time.time() + 20 * 60 * tries, slot_hour=-1)
                self.notify(f"⚠️ @{u} paylaşım olmadı ({msg}). {20 * tries} dk sonra tekrar denenecek.")
            else:
                self.db.update_post(p["id"], status="failed", tries=tries, error=msg)
                self.notify(f"❌ @{u} video {MAX_TRIES} denemede paylaşılamadı: {msg}\nPanelden tekrar deneyebilirsin.")
            return False

        if upload_path != video:
            upload_path.unlink(missing_ok=True)
        now = time.time()
        self.last_ig_post = now
        code = getattr(media, "code", "") or ""
        self.db.update_post(p["id"], status="posted", posted_at=now, media_pk=str(media.pk), code=code, error=None,
                            music=json.dumps(track) if track else None)
        # video dosyaları artık gerekmez, kapak resmi panel için kalır
        for f in (p["video"], video, video.with_suffix(".jpg") if video != Path(p["video"]) else None):
            if f:
                Path(f).unlink(missing_ok=True)
        left = len([q for q in self.db.queue(u) if q["status"] == "queued"])
        self.notify(
            f"🎬 @{u} reels paylaşıldı ({local(now):%H:%M}).\n"
            f"https://www.instagram.com/reel/{code}/\n"
            f"📦 Sırada {left} video kaldı.{music_note}" + ("\n⚠️ Sıra boşaldı, yeni video ekle!" if left == 0 else "")
        )
        return True

    # ---------- efekt & filigran ----------
    def fx_key(self, p) -> str | None:
        """Bu video için istenen efekt/filigran ayarı; hiçbiri yoksa None."""
        wm = f"@{p['username']}" if self.db.get("wm_on") else ""
        eff = p["effect"] or ""
        if not eff and not wm:
            return None
        return f"{eff}|{wm}|{self.db.get('wm_pos') if wm else ''}"

    async def prepare_effects(self, p) -> Path:
        """Efekt ve filigranı uygulanmış dosyayı döner (hazırsa yeniden yapmaz)."""
        lock = self._fx_locks.setdefault(p["id"], asyncio.Lock())
        async with lock:  # arka plan hazırlığı ile paylaşım aynı videoyu iki kez işlemesin
            p = self.db.post(p["id"]) or p
            return await self._prepare_effects(p)

    async def _prepare_effects(self, p) -> Path:
        original = Path(p["video"])
        key = self.fx_key(p)
        if not key:
            return original
        if p["processed"] and p["processed_key"] == key and Path(p["processed"]).exists():
            return Path(p["processed"])
        eff, wm, pos = key.split("|")
        out = original.with_name(f"{original.stem}.fx.mp4")
        tmp = out.with_suffix(".tmp.mp4")
        await asyncio.to_thread(effects.apply, original, tmp, eff, wm, pos)
        tmp.replace(out)
        self.db.update_post(p["id"], processed=str(out), processed_key=key)
        return out

    async def _prepare_upcoming(self):
        """Önümüzdeki 6 saatte paylaşılacak videoları arka planda hazırlar (paylaşım anı gecikmesin)."""
        now = time.time()
        for p in self.db.queue():
            if p["status"] != "queued" or not p["planned_at"] or p["planned_at"] - now > 6 * 3600:
                continue
            key = self.fx_key(p)
            if key and not (p["processed_key"] == key and p["processed"] and Path(p["processed"]).exists()):
                try:
                    await self.prepare_effects(p)
                except Exception as e:  # noqa: BLE001
                    log.warning("Efekt hazırlanamadı (%s): %s", p["id"], e)
                return  # her seferinde bir video

    # ---------- müzik ----------
    async def trending(self, u: str | None = None, force=False) -> list[dict]:
        """Trend müzikler (6 saatte bir yenilenir, tüm hesaplar ortak kullanır)."""
        if not force and self._trend["tracks"] and time.time() - self._trend["at"] < 6 * 3600:
            return self._trend["tracks"]
        w = self.workers.get(u) if u else None
        if not w or not w.ready:
            w = next((x for x in self.workers.values() if x.ready), None)
        if not w:
            return self._trend["tracks"]
        tracks = await self.ig(f"@{w.username} trend müzikleri okuyor", w.insta.trending_tracks)
        if not tracks:  # trend listesi gelmezse aramayla Türkçe popüler şarkı topla
            for q in ("türkçe pop", "trend", "türkçe rap", "tiktok türkçe"):
                try:
                    tracks += await self.ig("müzik aranıyor", w.insta.search_tracks, q)
                except Exception as e:  # noqa: BLE001
                    log.info("Müzik araması olmadı (%s): %s", q, e)
            tracks = list({str(t["audio_cluster_id"]): t for t in tracks}.values())
        tracks = [t for t in tracks if t.get("progressive_download_url")
                  or t.get("fast_start_progressive_download_url") or t.get("uri")]
        if tracks:
            self._trend = {"at": time.time(), "tracks": tracks}
        return self._trend["tracks"]

    async def track_for(self, p) -> dict | None:
        mode = p["music_mode"] or "none"
        if mode == "track" and p["music"]:
            return json.loads(p["music"])
        if mode != "auto":
            return None
        tracks = await self.trending(p["username"])
        if not tracks:
            raise RuntimeError("trend listesi boş")
        # İlk 15 trendden, hesabın son 7 günde kullanmadığı birini seç
        used = self.db.recent_music_ids(p["username"])
        fresh = [t for t in tracks[:15] if str(t["audio_cluster_id"]) not in used] or tracks[:15]
        return random.choice(fresh)

    async def rename_account(self, old: str, new: str):
        """Instagram'da kullanıcı adını değiştirir, bottaki bütün kayıtları yeni ada taşır."""
        w = self.workers.get(old)
        if not w or not w.ready:
            raise RuntimeError("Hesap giriş yapmamış")
        if self.db.account(new):
            raise RuntimeError(f"@{new} zaten botta ekli")
        await self.ig(f"@{old} kullanıcı adı değiştiriliyor", w.insta.change_username, new)
        self.db.rename_account(old, new)
        new_file = self.sessions / f"{new}.json"
        try:
            if w.insta.session_file.exists():
                w.insta.session_file.replace(new_file)
        except OSError:
            pass
        w.insta.session_file = new_file
        w.insta._save()
        self.workers[new] = self.workers.pop(old)
        self.notify(f"✏️ Kullanıcı adı değişti: @{old} → @{new}")
        await self.refresh_profile(new, quiet=True)
        self.wake()

    async def post_story(self, u, path: Path, kind: str, thumb: Path | None, link: str = "", keep_thumb: Path | None = None,
                         link_y: float = 0.78, link_box: tuple = (0.5, 0.06)):
        """Hikayeyi paylaşır ve izlenme takibi için kaydeder. keep_thumb: panelde gösterilecek küçük resim."""
        w = self.workers.get(u)
        if not w or not w.ready:
            raise RuntimeError("Hesap giriş yapmamış")
        try:
            story = await self.ig(f"@{u} hikaye paylaşıyor", w.insta.upload_story, path, kind, thumb, link, link_y, link_box)
        except Exception:
            if keep_thumb:
                Path(keep_thumb).unlink(missing_ok=True)
            raise
        finally:
            for f in (path, thumb):
                if f:
                    Path(f).unlink(missing_ok=True)
        sid = self.db.add_story(u, str(getattr(story, "pk", "") or ""), kind, link or None,
                                str(keep_thumb) if keep_thumb else None)
        link_note = ""
        if link:
            ok_link = await self.ig(f"@{u} hikaye bağlantısı kontrol ediliyor", w.insta.story_has_link, story)
            self.db.update_story(sid, link_ok=int(ok_link))
            link_note = (f"\n🔗 {link}" if ok_link else
                         f"\n⚠️ Instagram bağlantıyı hikayeye koymadı ({link}). Hesapta bağlantı çıkartması kısıtlı olabilir: "
                         "Instagram uygulamasında hikaye oluştur → çıkartmalar → 'Bağlantı' var mı bak.")
        self.notify(f"📸 @{u} hikaye paylaşıldı." + link_note + "\n👁 İzlenmeler panelde ve 24 saat sonra burada.")
        return sid

    async def delete_story(self, sid):
        """Hikayeyi Instagram'dan siler ve listeden kaldırır."""
        st = self.db.story(sid)
        if not st:
            return
        if st["media_pk"]:
            w = self.workers.get(st["username"])
            if not w or not w.ready:
                raise RuntimeError("Hesap giriş yapmamış")
            await self.ig(f"@{st['username']} hikaye siliyor", w.insta.delete_story, st["media_pk"])
        if st["thumb"]:
            Path(st["thumb"]).unlink(missing_ok=True)
        self.db.delete_story(sid)

    async def refresh_story(self, sid) -> dict | None:
        st = self.db.story(sid)
        if not st or not st["media_pk"]:
            return None
        w = self.workers.get(st["username"])
        if not w or not w.ready:
            raise RuntimeError("Hesap giriş yapmamış")
        v = await self.ig(f"@{st['username']} hikaye izlenmeleri okunuyor", w.insta.story_views, st["media_pk"])
        final = int(time.time() - st["posted_at"] >= 24 * 3600)
        self.db.update_story(sid, views=v["views"], likes=v["likes"], viewers=json.dumps(v["viewers"]),
                             checked_at=time.time(), final=final)
        return v

    async def collect_story_views(self, limit=2):
        """Son 24 saatteki hikayelerin izlenmelerini 30 dakikada bir günceller, 24. saatte özet gönderir."""
        now, done = time.time(), 0
        for st in self.db.stories(limit=50):
            if st["final"] or not st["media_pk"] or now - st["posted_at"] > 30 * 3600:
                continue
            age = now - st["posted_at"]
            due_final = age >= 23.5 * 3600
            if st["checked_at"] and now - st["checked_at"] < 30 * 60 and not due_final:
                continue
            w = self.workers.get(st["username"])
            if not w or not w.ready:
                continue
            try:
                v = await self.refresh_story(st["id"])
            except Exception as e:  # noqa: BLE001
                log.info("Hikaye izlenmesi alınamadı (%s): %s", st["id"], e)
                self.db.update_story(st["id"], checked_at=now)
                continue
            if due_final and v is not None:
                self.db.update_story(st["id"], final=1)
                self.notify(f"📸 @{st['username']} hikayesi ({fmt_time(st['posted_at'])}) 24 saatte:\n"
                            f"👁 {v['views']} kişi gördü  ❤️ {v['likes']} beğeni")
            done += 1
            if done >= limit:
                break

    # ---------- istatistik ----------
    async def collect_metrics(self, limit=3):
        now = time.time()
        done = 0
        recent = self.db.posted(limit=200)
        for p in recent:
            if not p["posted_at"] or not p["media_pk"]:
                continue
            have = self.db.metrics(p["id"])
            due = [cp for cp in CHECKPOINTS if cp not in have and now >= p["posted_at"] + cp * 3600]
            if not due:
                continue
            w = self.workers.get(p["username"])
            if not w or not w.ready:
                continue
            try:
                stats = await self.ig(f"@{p['username']} istatistik okunuyor", w.insta.media_stats, p["media_pk"])
            except Exception as e:  # noqa: BLE001
                log.warning("İstatistik alınamadı (%s): %s", p["id"], e)
                continue
            # Bot kapalı kaldıysa kaçırılan ölçümlerden sadece en büyüğü kaydedilir
            self.db.save_metric(p["id"], max(due), stats)
            done += 1
            self._dirty = True  # yeni veri: plan yeniden hesaplanır
            if 24 in due:
                self.notify(
                    f"📊 @{p['username']} {fmt_time(p['posted_at'])} reels'i 24 saatte: "
                    f"👁 {stats['views']}  ❤️ {stats['likes']}  💬 {stats['comments']}"
                    + (f"  🔖 {stats['saves']}" if stats.get("saves") is not None else "")
                    + (f"  ↗️ {stats['shares']}" if stats.get("shares") is not None else "")
                )
            if done >= limit:
                break
        return done

    # ---------- ana döngü ----------
    async def cleanup_media(self, min_age: float = 6 * 3600):
        """Hiçbir videoya/hikayeye ait olmayan eski dosyaları siler (yarım kalan yüklemeler vb.)."""
        def work():
            used = set()
            for p in self.db.queue() + self.db.posted(limit=100000):
                for k in ("video", "thumb", "processed", "cover"):
                    if p[k]:
                        used.add(Path(p[k]).name)
            for st in self.db.stories(limit=100000):
                if st["thumb"]:
                    used.add(Path(st["thumb"]).name)
            now, freed = time.time(), 0
            for f in self.media.glob("*"):
                try:
                    if f.is_file() and f.name not in used and now - f.stat().st_mtime > min_age:
                        freed += f.stat().st_size
                        f.unlink()
                except OSError:
                    pass
            return freed
        freed = await asyncio.to_thread(work)
        if freed:
            log.info("Kullanılmayan dosyalar silindi: %d MB", freed // 1048576)
        return freed

    async def run(self):
        self.loop = asyncio.get_running_loop()
        # Yarıda kalmış paylaşım: Instagram'a gitmiş olabilir, tekrar atıp çift paylaşım yapma
        for p in self.db.queue():
            if p["status"] == "posting":
                self.db.update_post(p["id"], status="failed",
                                    error="Bot paylaşım sırasında yeniden başladı. Instagram'da paylaşılmış olabilir, kontrol et.")
        self.sync()
        try:
            await self.cleanup_media()
        except Exception:  # noqa: BLE001
            log.exception("Dosya temizliği")
        last_plan = 0.0
        while True:
            replan = self._dirty or time.time() - last_plan > 300
            if replan:
                self._dirty = False
                last_plan = time.time()
            try:
                await self.tick(replan)
            except Exception:  # noqa: BLE001
                log.exception("Döngü hatası")
            self._wake.clear()
            try:
                await asyncio.wait_for(self._wake.wait(), TICK)
            except asyncio.TimeoutError:
                pass

    def why_late(self, p) -> str:
        """Saati geçmiş ama paylaşılmamış video neden bekliyor (panelde ve bildirimde gösterilir)."""
        if not self.db.get("running"):
            return "Bot durdurulmuş: Plan sekmesinden ya da /baslat ile başlat"
        acc = self.db.account(p["username"])
        if not acc or not acc["active"]:
            return "Bu hesabın otomatik paylaşımı kapalı (Hesaplar → hesap → Otomatik paylaşım)"
        w = self.workers.get(p["username"])
        if not w or not w.ready:
            if w and w.insta.codes.waiting:
                return "Hesap doğrulama kodu bekliyor: kodu panelden gir"
            err = (w.last_error if w else "") or "giriş bekleniyor"
            return f"Hesap Instagram'a giriş yapamadı: {err}"
        if self.busy:
            return f"Sırada, şu an başka işlem var: {self.busy}"
        return "Sırada, birazdan atılacak (paylaşımlar arası en az 2 dk)"

    def _notify_late(self, now: float):
        for p in self.db.queue():
            if p["status"] != "queued" or not p["planned_at"] or now - p["planned_at"] < 5 * 60:
                continue
            if p["id"] in self._late_notified:
                continue
            reason = self.why_late(p)
            if reason.startswith("Sırada"):
                continue
            self._late_notified.add(p["id"])
            self.notify(f"⏰ @{p['username']} {local(p['planned_at']):%H:%M} videosu paylaşılamadı.\nSebep: {reason}")

    async def tick(self, replan: bool):
        now = time.time()
        # 1) giriş
        for u, w in list(self.workers.items()):
            acc = self.db.account(u)
            if not acc or not acc["active"] or w.ready or w.logging_in or w.blocked:
                continue
            if now >= w.next_login_at:
                await self.login(u)
                await asyncio.sleep(5)

        # 2) plan
        if replan:
            await asyncio.to_thread(self.plan)

        self._notify_late(now)
        if not self.db.get("running"):
            return

        # 3) zamanı gelen paylaşım (turda bir tane)
        if now - self.last_ig_post >= 2 * 60 or self.last_ig_post == 0:
            for p in self.db.queue():
                if p["status"] != "queued" or not p["planned_at"] or p["planned_at"] > now:
                    continue
                # Elle saat verilen video tam zamanında (2 dk aralıkla) atılır; otomatikler arasında 10 dk olur
                if p["slot_hour"] != -1 and self.last_ig_post and now - self.last_ig_post < 10 * 60:
                    continue
                acc = self.db.account(p["username"])
                if not acc or not acc["active"]:
                    continue
                if await self.publish(p):
                    self.wake()
                    break

        # 4) istatistik
        await self.collect_metrics()
        await self.collect_story_views()

        # 5) yaklaşan videoların efektini arka planda hazırla
        if self._fx_task is None or self._fx_task.done():
            self._fx_task = asyncio.create_task(self._prepare_upcoming())
