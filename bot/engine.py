"""Çok hesaplı post takip & yorum motoru.

Mantık:
- Her Instagram hesabı KENDİ takip ettiği kişileri gezer (liste Instagram'dan otomatik çekilir).
- Tarama: önce ana akış yenilenir (tek istekte birçok yeni post), sonra profiller tek tek
  hızlıca kontrol edilir. Yeni bir post (fotoğraf/carousel, Reels hariç) kuyruğa girer.
- Her posta SADECE BİR hesap yorum atar. Aynı kişiyi birden fazla hesap takip ediyorsa
  sıra döner: 1. postu A, 2. postu B, 3. postu C ... (kişi başına ayrı sıra).
- Saatlik limit hesap başınadır ve saate yayılır (limit 8 ise ~7,5 dk'da bir, rastgele kaydırmalı).
- Her hesap X saat çalışır, Y dakika dinlenir; dinlenmeler hesaplar arasında kaydırılır.
- Kuyrukta belirli süreyi (varsayılan 2 saat) geçen post düşer.
"""
import asyncio
import json
import logging
import os
import random
import re
import time
from pathlib import Path
from typing import Callable

from instagrapi.exceptions import FeedbackRequired, PleaseWaitFewMinutes

from .db import DB
from .insta import is_post, is_reel
from .media import prepare_post, prepare_story

log = logging.getLogger(__name__)

DEFAULTS = {
    "running": 1,
    "hourly_limit": 8,      # hesap başına saatte en fazla yorum
    "work_min": 180,        # çalışma süresi (dk)
    "rest_min": 60,         # dinlenme süresi (dk), 0 = dinlenme yok
    "queue_max_min": 60,    # yorumlanamayan post kuyrukta en fazla bu kadar bekler (dk)
    "target_hourly_max": 2, # aynı kişinin postlarına 1 saatte en fazla kaç yorum (tüm hesaplar toplam)
    "scan_delay": 2,        # iki profil kontrolü arası bekleme (sn)
    "pass_rest_min": 1,     # bir tam tur bitince yeni tura kadar bekleme (dk)
    "notify_comments": 0,   # her yorumda Telegram bildirimi
}
# Reels modu hesaplarının ayrı ayarlanabilen değerleri (ayarlanmamışsa normal değer kullanılır)
REEL_KEYS = ("hourly_limit", "work_min", "rest_min", "queue_max_min", "target_hourly_max", "scan_delay", "pass_rest_min")
LIMIT_PAUSE = 60 * 60
SCAN_FAIL_STREAK = 8           # art arda bu kadar profil açılamazsa sorun hesaptadır
SCAN_FAIL_PAUSE = 60 * 60      # o zaman hesabın taraması bu kadar durur (yorum atmaya devam eder)          # Instagram kısıtlarsa hesap bu kadar dinlenir
FOLLOW_REFRESH = 12 * 3600     # takip listesi bu sıklıkla yenilenir
SOURCE_REFRESH = 12 * 3600     # kaynak profillerin takip listesi bu sıklıkla yenilenir
SHARED_SKIP = 3 * 60
IDLE_FOREVER = 4102444800        # süresiz bekletme (2100 yılı)
STATS_EVERY = 5 * 60            # paylaşım istatistikleri bu sıklıkla yenilenir
STORY_STATS_AGE = 48 * 3600     # hikaye izleyenleri Instagram'da 48 saat görülebilir
POST_STATS_AGE = 7 * 86400
COMMENT_FAIL_PAUSE = 3          # bir hesap art arda bu kadar yorumda hata alırsa 1 saat dinlenir
TARGET_FAIL_SKIP = 2            # bir kişinin 24 saatte bu kadar postuna yorum atılamazsa o kişi atlanır           # bir kişiyi başka hesap az önce kontrol ettiyse atla
MAX_SLOW = 8.0
PHONE_REQUESTS_EVERY = 30 * 60   # telefon modunda takip istekleri bu sıklıkla (bildirimler ekranından) okunur
REQUESTS_EVERY = 10 * 60       # gelen takip istekleri bu sıklıkla sayılır                 # kısıt gelince tarama en fazla bu kat yavaşlar


def _post_closed(e: Exception) -> bool:
    """Postun sahibi yorumları kapatmış/kısıtlamış: hesabın suçu değil."""
    s = f"{e} {_ig_message(e)}".lower()
    return any(k in s for k in ("comments on this post", "comments have been limited", "commenting has been turned off",
                                "comments are turned off", "commenting is turned off", "comments are disabled",
                                "comments disabled", "commenting is disabled"))


def _limited(e: Exception) -> bool:
    s = str(e).lower()
    return (isinstance(e, (PleaseWaitFewMinutes, FeedbackRequired)) or "429" in s or "please wait" in s
            or "been limited" in s or "feedback_required" in s or "we restrict certain" in s)


def _ig_message(e: Exception | None) -> str:
    """Instagram'ın hata cevabındaki asıl mesaj (feedback_message vb.)."""
    if e is None:
        return ""
    parts = []
    for attr in ("feedback_title", "feedback_message", "message"):
        v = getattr(e, attr, None)
        if isinstance(v, str) and v and v not in parts:
            parts.append(v)
    resp = getattr(e, "response", None)
    try:
        data = resp.json() if resp is not None else {}
    except Exception:  # noqa: BLE001
        data = {}
    for k in ("feedback_title", "feedback_message", "message", "spam"):
        v = data.get(k) if isinstance(data, dict) else None
        if isinstance(v, str) and v and v not in parts:
            parts.append(v)
    return (" | ".join(parts) or _short(e))[:300]


def _short(e: Exception) -> str:
    return f"{type(e).__name__}: {e}"[:200]


def _explain(e: Exception) -> str:
    """Instagram profil hatalarını anlaşılır Türkçeye çevirir."""
    s = f"{type(e).__name__} {e}"
    if "ClientNeedsUpgrade" in s or "version of Instagram is out of date" in s:
        return ("Instagram girişi \"uygulama eski\" diyerek reddetti. Bu hata sık giriş denemesi yapılan "
                "IP/proxy'lere de verilir. Bot 3 saat bekleyip tekrar deneyecek. En garantisi: hesaba telefondan "
                "girip panelde Session ID ile giriş yapmak")
    if "JSONDecodeError" in s or "Expecting value" in s:
        return ("Instagram boş/anlamsız cevap verdi (genelde oturum düşmüş, hesaptan çıkış yapılmış ya da IP/proxy "
                "Instagram tarafından engellenmiş demek). Telefondan hesaba girip panelde yeni Session ID ile giriş yap; "
                "olmazsa proxy'yi değiştir")
    if "ContactPoint" in s or "email or confirmed phone" in s:
        return ("hesapta onaylı e-posta/telefon yok. Instagram uygulamasından "
                "Ayarlar → Hesap Merkezi → Kişisel bilgiler kısmına e-posta veya telefon ekleyip onayla")
    if "Business Accounts can't be private" in s or "can't be private" in s:
        return ("işletme hesabı gizli olamaz. Uygulamadan Ayarlar → Hesap türü ve araçlar → "
                "Kişisel hesaba geç, sonra tekrar dene")
    if "username" in s.lower() and ("taken" in s.lower() or "isn't available" in s.lower() or "not available" in s.lower()):
        return "bu kullanıcı adı alınmış, başka bir ad dene"
    return _short(e)


def _fingerprint(row) -> tuple:
    """Bu alanlar değişince hesabın bağlantısı baştan kurulur."""
    keys = row.keys()
    return (row["password"], row["proxy"], row["sessionid"],
            bool(row["phone"]) if "phone" in keys else False, int(row["phone_slot"] or 0) if "phone_slot" in keys else 0,
            (row["phone_backend"] or "") if "phone_backend" in keys else "")


class Worker:
    """Tek bir Instagram hesabı ve çalışma durumu."""

    def __init__(self, row, insta):
        self.username = row["username"]
        self.active = bool(row["active"])
        self.scan_own = bool(row["scan_own"]) if "scan_own" in row.keys() else True
        self.reels_mode = bool(row["reels_mode"]) if "reels_mode" in row.keys() else False
        self.reels_any = bool(row["reels_any"]) if "reels_any" in row.keys() else False   # takip şartı yok
        self.wa_notify = bool(row["wa_notify"]) if "wa_notify" in row.keys() else False   # bulduğu reels → WhatsApp
        self.role = (row["role"] or "both") if "role" in row.keys() else "both"   # both | comment | scan
        self.phone = bool(row["phone"]) if "phone" in row.keys() else False      # 📱 Telefon modu
        self.cycle_start = int(row["cycle_start"] or 0) if "cycle_start" in row.keys() else 0
        self.idle_until = int(row["idle_until"] or 0) if "idle_until" in row.keys() else 0
        self.proxy = row["proxy"] or ""
        self.fingerprint = _fingerprint(row)
        self.insta = insta
        self.lock = asyncio.Lock()          # instagrapi istemcisi aynı anda tek iş yapsın
        self.paused_until = 0.0
        self.login_failures = 0
        self.next_login_at = 0.0
        self.logging_in = False
        self.last_error: str | None = None
        self.comment_error: str | None = None   # son yorum denemesinin hatası (başarıda silinir)
        self.login_task: asyncio.Task | None = None
        self.scan_task: asyncio.Task | None = None
        self.setup_task: asyncio.Task | None = None
        self.req_task: asyncio.Task | None = None
        self.requests: int | None = None    # gelen takip isteği sayısı
        self.requests_more = False
        self.requests_at = 0.0
        self.next_follow_at = 0.0
        self.login_wake = asyncio.Event()
        self.wake = asyncio.Event()
        self.next_comment_at = 0.0
        self.commenting = False
        self.slow = 1.0                     # tarama yavaşlatma katsayısı
        self.scan_pos = 0
        self.scan_total = 0
        self.scanning = False
        self.last_pass_at = 0.0
        self.pass_started = 0.0
        self.last_pass_dur = 0              # son tam turun süresi (sn)
        self.force_follows = False
        self.comment_fails = 0              # art arda başarısız yorum sayısı
        self.scan_fails = 0                 # art arda açılamayan profil sayısı
        self.scan_paused_until = 0.0        # profiller hep hata verirse tarama bu zamana kadar durur
        self.feedback_hits: list[float] = []  # son 1 saatte Instagram'ın "kısıtlama" cevapları

    @property
    def connected(self) -> bool:
        return self.active and self.insta.logged_in

    @property
    def does_scan(self) -> bool:
        return self.role != "comment" and not self.phone   # telefon hesabı API ile hiç profil okumaz

    @property
    def does_comment(self) -> bool:
        return self.role != "scan"

    @property
    def idle(self) -> bool:
        return time.time() < self.idle_until

    @property
    def ready(self) -> bool:
        """İşlem yapabilir: bağlı, kısıtlı değil, bekletmede değil."""
        return self.connected and time.time() >= self.paused_until and not self.idle

    async def call(self, fn, *args):
        async with self.lock:
            return await asyncio.to_thread(fn, *args)


class Engine:
    def __init__(self, db: DB, notify, make_insta: Callable, send_to=None):
        self.db = db
        self.notify = notify            # async def notify(text)
        self.send_to = send_to          # async def send_to(chat_id, text): başka bir Telegram hesabına
        self.make_insta = make_insta    # row -> Insta
        self.workers: dict[str, Worker] = {}
        self.processing: set[str] = set()
        self.anchor = time.time()       # çalışma/dinlenme döngüsünün başlangıcı
        self._wake = asyncio.Event()
        self._tasks: set[asyncio.Task] = set()
        self._warned_empty: set[str] = set()
        self._sources_wake = asyncio.Event()
        self._wa_queue: asyncio.Queue = asyncio.Queue(maxsize=500)
        self.post_tried: dict[str, set[str]] = {}   # post -> hata alan hesaplar
        self._source_retry: dict[str, float] = {}
        self._shares_wake = asyncio.Event()
        self._share_next: dict[str, float] = {}
        self._stats_wake = asyncio.Event()
        self._late_seen: set[str] = set()
        self.scan_events: list[tuple[float, str]] = []   # (zaman, 'found' | 'late' | 'error') teşhis için
        self._stats_force: set[int] = set()
        if not db.get("mig_q60"):          # kuyruk süresi 2 saatten 1 saate indirildi
            db.set("queue_max_min", 60)
            db.set("mig_q60", 1)

    # ---------- yardımcılar ----------
    def setting(self, key) -> int:
        return int(self.db.get(key, DEFAULTS[key]))

    def kset(self, kind: str, key: str) -> int:
        """'reel' için Reels modu ayarı (yoksa normal ayar), 'post' için normal ayar."""
        if kind == "reel" and key in REEL_KEYS:
            v = self.db.get("reel_" + key)
            if v is not None:
                return int(v)
        return self.setting(key)

    def wset(self, w: "Worker", key: str) -> int:
        """Hesabın kendi modundaki ayar."""
        return self.kset("reel" if w.reels_mode else "post", key)

    def wake(self):
        self._wake.set()

    def wake_all(self):
        self._wake.set()
        for w in self.workers.values():
            w.wake.set()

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

    @staticmethod
    async def _wsleep(w: Worker, seconds):
        w.wake.clear()
        try:
            await asyncio.wait_for(w.wake.wait(), timeout=max(0, seconds))
        except asyncio.TimeoutError:
            pass

    def ready_workers(self) -> list[Worker]:
        return [w for w in self.workers.values() if w.ready]

    # ---------- çalışma / dinlenme ----------
    def phase(self, w: Worker) -> tuple[str, int | None]:
        """('work' | 'rest', bu evrenin bitmesine kalan saniye). Dinlenmeler hesaplar arasında kaydırılır."""
        work, rest = self.wset(w, "work_min") * 60, self.wset(w, "rest_min") * 60
        if rest <= 0:
            return "work", None
        cycle = work + rest
        # Her hesabın kendi saati var: eklendiği an çalışarak başlar, başka hesap eklenince kaymaz
        pos = (time.time() - (w.cycle_start or self.anchor)) % cycle
        if pos < work:
            return "work", int(work - pos)
        return "rest", int(cycle - pos)

    def working(self, w: Worker) -> bool:
        return self.phase(w)[0] == "work"

    def status(self, w: Worker) -> str:
        if not w.active:
            return "off"
        if w.insta.codes.waiting:
            return "code"
        if not w.insta.logged_in:
            if getattr(w.insta, "need_manual", False):
                return "phonelogin"     # telefonda Instagram'a elle giriş bekleniyor
            return "login" if w.logging_in or w.next_login_at <= time.time() else "error"
        if w.idle:
            return "idle"
        if time.time() < w.paused_until:
            return "limited"
        if not self.comment_ready(w):
            return "setup"      # hazırlıkta: mola yok, takip devam eder
        if not self.working(w):
            return "rest"
        return "ready"

    # ---------- hesap hazırlama ----------
    def comment_ready(self, w: Worker) -> bool:
        """Hazırlıktaki hesap, takip sayısı eşiğe ulaşana kadar taramaz ve yorum atmaz."""
        s = self.db.setup_get(w.username)
        if not s or s["status"] in ("done", "cancelled"):
            return True
        if s["status"] != "follow":
            return False
        return self.db.fq_counts(w.username).get("done", 0) >= s["start_after"]

    def ensure_setups(self):
        for w in self.workers.values():
            s = self.db.setup_get(w.username)
            if s and s["status"] not in ("done", "cancelled") and not (w.setup_task and not w.setup_task.done()):
                w.setup_task = self._spawn(self._setup_loop(w))
                w.wake.set()

    def cancel_setup(self, username: str) -> bool:
        w = self.workers.get(username)
        if w and w.setup_task:
            w.setup_task.cancel()
        ok = self.db.setup_delete(username)
        self.wake_all()
        return ok

    def retry_profile(self, username: str) -> bool:
        s = self.db.setup_get(username)
        if not s:
            return False
        self.db.setup_update(username, status="profile", log="")
        self.ensure_setups()
        w = self.workers.get(username)
        if w:
            w.wake.set()
        return True

    async def _setup_loop(self, w: Worker):
        while self.workers.get(w.username) is w:
            s = self.db.setup_get(w.username)
            if not s or s["status"] in ("done", "cancelled"):
                return
            # Hesap hazırlığı (profil, takip listesi, takip etme) molayı ve bekletmeyi beklemez:
            # takip zaten kendi aralığıyla (günlük sınır, takipler arası bekleme) yavaş yapılır
            can = w.connected and time.time() >= w.paused_until
            if w.phone and time.time() < w.insta.manual_until:
                can = False      # ekran panelden kullanılıyor
            if not (self.setting("running") and can):
                await self._wsleep(w, 20)
                continue
            try:
                if s["status"] == "profile":
                    if await self._apply_profile(w, s):
                        return      # kullanıcı adı değişti, yeni ad ile devam edilecek
                elif s["status"] == "queue":
                    await self._build_follow_queue(w, s)
                elif s["status"] == "follow":
                    await self._follow_step(w, s)
            except asyncio.CancelledError:
                raise
            except Exception as e:  # noqa: BLE001
                if _limited(e):
                    await self._on_limit(w, "hazırlık/takip")
                    continue
                log.exception("@%s hazırlık hatası", w.username)
                w.last_error = _short(e)
                await self._wsleep(w, 120)

    async def _apply_profile(self, w: Worker, s) -> bool:
        u, errs, done = w.username, [], []

        async def step(name, fn, *args, **kw):
            try:
                await w.call(lambda: fn(*args, **kw))
                done.append(name)
            except Exception as e:  # noqa: BLE001
                if _limited(e):
                    raise
                errs.append(f"{name}: {_explain(e)}")
            await asyncio.sleep(random.uniform(5, 15))

        if s["photo"]:
            await step("profil fotoğrafı", w.insta.change_picture, s["photo"])
        if s["full_name"]:
            await step("ad soyad", w.insta.set_full_name, s["full_name"])
        if s["bio"]:
            await step("biyografi", w.insta.set_bio, s["bio"])
        if s["private"] == 1:
            await step("gizli profil", w.insta.set_private)
        elif s["private"] == 2:
            await step("herkese açık profil", w.insta.set_public)
            if "professional" in s.keys() and s["professional"]:
                await step("profesyonel hesap (dijital içerik üreticisi)", w.insta.make_creator)

        new = (s["new_username"] or "").strip().lower()
        renamed = False
        if new and new == u and w.phone:
            # telefonda ad panelde değişmiş ama Instagram'da değişmemiş olabilir: aynıysa telefon dokunmadan geçer
            await step("kullanıcı adı", w.insta.edit_profile, username=new)
        elif new and new != u:
            if self.db.ig_get(new):
                errs.append(f"kullanıcı adı: @{new} zaten panelde kayıtlı")
            else:
                try:
                    await w.call(lambda: w.insta.edit_profile(username=new))
                    renamed = True
                    done.append(f"kullanıcı adı → @{new}")
                except Exception as e:  # noqa: BLE001
                    if _limited(e):
                        raise
                    errs.append(f"kullanıcı adı: {_explain(e)}")

        # takip listesi daha önce hazırlandıysa (profil tekrar denendi) kaldığı yerden devam et
        nxt = "follow" if sum(self.db.fq_counts(u).values()) else "queue"
        self.db.setup_update(u, status=nxt, log="; ".join(errs)[:500])
        msg = f"🛠 @{u} profil düzenlendi: " + (", ".join(done) or "değişiklik yok")
        if errs:
            msg += "\n⚠️ Yapılamayan:\n• " + "\n• ".join(errs)
            msg += "\n\nDüzelttikten sonra panelde hesabın kartından “Profili tekrar dene”ye bas."
        await self.notify(msg)

        if renamed:
            if w.phone:
                # telefonun verisi ve modeli eski ada bağlı kalsın (giriş ve cihaz değişmesin)
                row = self.db.ig_get(u)
                if not (row["phone_key"] if "phone_key" in row.keys() else ""):
                    self.db.ig_update(u, phone_key=u)
            else:
                old_file = w.insta.session_file
                new_file = old_file.with_name(f"{new}.json")
                try:
                    w.insta.cl.dump_settings(old_file)
                    old_file.rename(new_file)
                except OSError:
                    log.warning("Oturum dosyası taşınamadı")
            self.db.rename_account(u, new)
            self.sync()
            return True
        return False

    async def _build_follow_queue(self, w: Worker, s):
        u, source = w.username, (s["source"] or "").strip().lower()
        if not source:
            self.db.setup_update(u, status="done")
            await self.notify(f"✅ @{u} hazırlığı bitti (takip kaynağı seçilmedi).")
            return
        # Telefon hesabı API ile liste okumaz: listeyi API ile bağlı başka bir hesap okur (sadece okuma)
        reader = w
        if w.phone:
            helpers = sorted((x for x in self.workers.values() if not x.phone and x.ready),
                             key=lambda x: not x.does_scan)
            if not helpers:
                w.last_error = "Takip listesini okumak için API ile bağlı (telefon modu kapalı) bir hesap lazım"
                await self._wsleep(w, 600)
                return
            reader = helpers[0]
        rows = self.db.follows_of(source) if source in self.workers else []
        if rows:
            users = [(r["pk"], r["username"]) for r in rows]
        else:
            pk = await reader.call(reader.insta.user_pk, source)
            await asyncio.sleep(random.uniform(2, 5))
            users = [(x[0], x[1]) for x in await reader.call(reader.insta.following_of, pk)]
        await asyncio.sleep(random.uniform(2, 5))
        if w.phone:
            mine, me = set(), None
            try:
                me = await reader.call(reader.insta.user_pk, u)
                await asyncio.sleep(random.uniform(2, 5))
                mine = {x[0] for x in await reader.call(reader.insta.following_of, me)}
            except Exception as e:  # noqa: BLE001  (gizli hesapsa okunamaz: telefonda "zaten takipte" görülür)
                if _limited(e):
                    raise
                log.info("@%s takip ettikleri okunamadı: %s", u, e)
        else:
            mine = {x[0] for x in await w.call(w.insta.following)}
            me = w.insta.my_pk()
        todo = [(pk, un) for pk, un in users if pk not in mine and pk != me]
        random.shuffle(todo)
        self.db.fq_fill(u, todo)
        for pk, un in users:            # zaten takip ettikleri de listesine girsin
            if pk in mine:
                self.db.add_follow(u, pk, un)
        self.db.setup_update(u, status="follow")
        await self.notify(
            f"👥 @{u}: @{source} hesabının takip ettiği {len(users)} kişiden {len(todo)} kişi takip edilecek "
            f"(~{s['follow_hours']} saate yayılarak, günde en fazla {s['daily_max']}). "
            f"{s['start_after']} takibe ulaşınca yorum görevine başlayacak."
        )

    async def _follow_step(self, w: Worker, s):
        u = w.username
        counts = self.db.fq_counts(u)
        total = sum(counts.values())
        if not counts.get("pending"):
            self.db.setup_update(u, status="done")
            await self.notify(f"✅ @{u} hazırlığı bitti: {counts.get('done', 0)} kişi takip edildi.")
            self.wake_all()
            return
        now = time.time()
        if self.db.fq_done_since(u, 86400) >= s["daily_max"]:
            await self._wsleep(w, 600)   # günlük takip sınırı doldu
            return
        if now < w.next_follow_at:
            await self._wsleep(w, min(60, w.next_follow_at - now))
            return
        if w.phone and now < w.insta.manual_until:
            await self._wsleep(w, 30)    # ekran panelden kullanılıyor
            return
        row = self.db.fq_next(u)
        try:
            if w.phone:   # gerçek uygulamada profili açıp Takip et'e basar
                await w.call(w.insta.follow_user, row["target_username"])
            else:
                await w.call(w.insta.follow, row["target_pk"])
        except Exception as e:  # noqa: BLE001
            if _limited(e):
                raise
            log.warning("@%s → @%s takip edilemedi: %s", u, row["target_username"], e)
            self.db.fq_mark(u, row["target_pk"], "skipped")
            w.next_follow_at = time.time() + 30
            return
        self.db.fq_mark(u, row["target_pk"], "done")
        self.db.add_follow(u, row["target_pk"], row["target_username"])
        interval = max(20.0, s["follow_hours"] * 3600 / max(1, total))
        w.next_follow_at = time.time() + interval * random.uniform(0.6, 1.4)
        done = counts.get("done", 0) + 1
        if done == s["start_after"]:
            await self.notify(f"💬 @{u} {done} kişiyi takip etti, artık yorum görevine de başladı "
                              "(takip etmeye devam ediyor).")
            self.wake_all()

    # ---------- hesaplar ----------
    def _assign_cycles(self, rows):
        """Saati olmayan hesaplara başlangıç verir. Yeni hesap hemen çalışarak başlar;
        eski kurulumdan gelen hesaplar dinlenmeleri çakışmasın diye aralıklı dağıtılır."""
        missing = [r["username"] for r in rows if not (r["cycle_start"] or 0)]
        if not missing:
            return False
        now = int(time.time())
        cycle = (self.setting("work_min") + self.setting("rest_min")) * 60 or 1
        first = not self.workers and len(missing) > 1
        for i, u in enumerate(missing):
            start = now - int(i * cycle / len(missing)) if first else now
            self.db.ig_update(u, cycle_start=start)
        return True

    def sync(self):
        """Veritabanındaki hesap listesiyle çalışan hesapları eşitler."""
        rows = list(self.db.ig_accounts())
        if self._assign_cycles(rows):
            rows = list(self.db.ig_accounts())
        names = {r["username"] for r in rows}
        phone_on = {r["username"] for r in rows if "phone" in r.keys() and r["phone"]}
        slots_on = {int(r["phone_slot"] or 0) for r in rows if "phone" in r.keys() and r["phone"]}
        for u, w in list(self.workers.items()):
            # silindi ya da telefon modu kapandı: telefonu kaldır (veri kalır). Ad değiştiyse aynı telefon kullanılır.
            if w.phone and u not in phone_on and w.fingerprint[4] not in slots_on:
                self._spawn(self._phone_remove(w))
            if u not in names:
                self._drop(u)
        new: dict[str, Worker] = {}
        for row in rows:
            u = row["username"]
            w = self.workers.get(u)
            fp = _fingerprint(row)
            if w is None or w.fingerprint != fp:
                if w:
                    if w.fingerprint[2] != fp[2] and fp[2]:
                        try:   # yeni sessionid girildi: eski oturum dosyasını bırak
                            w.insta.session_file.unlink(missing_ok=True)
                        except OSError:
                            pass
                    self._drop(u)
                w = Worker(row, self.make_insta(row))
                if not w.phone:   # telefon hesabı API kullanmaz: tarama yok
                    w.scan_task = self._spawn(self._scan_loop(w))
                # takip isteği sayımı: telefonda bildirimler ekranından okunur
                w.req_task = self._spawn(self._requests_loop(w))
                w.setup_task = None
            else:
                if w.phone and w.active and not row["active"]:
                    self._spawn(self._phone_stop(w))   # kapatılan hesabın telefonu RAM yemesin
                w.active = bool(row["active"])
                w.scan_own = bool(row["scan_own"])
                w.reels_mode = bool(row["reels_mode"])
                w.reels_any = bool(row["reels_any"]) if "reels_any" in row.keys() else False
                w.wa_notify = bool(row["wa_notify"]) if "wa_notify" in row.keys() else False
                w.role = row["role"] or "both"
                w.cycle_start = int(row["cycle_start"] or 0)
                w.idle_until = int(row["idle_until"] or 0)
            new[u] = w
        self.workers = new
        self.ensure_logins()
        self.ensure_setups()
        self.wake_all()

    async def _phone_stop(self, w: Worker):
        try:
            await w.call(w.insta.phone.stop)
        except Exception as e:  # noqa: BLE001
            log.warning("@%s telefonu kapatılamadı: %s", w.username, e)
        w.insta.logged_in = False

    async def _phone_remove(self, w: Worker):
        try:
            await w.call(w.insta.phone.remove)
        except Exception as e:  # noqa: BLE001
            log.warning("@%s telefonu kaldırılamadı: %s", w.username, e)

    def _drop(self, username):
        w = self.workers.pop(username, None)
        if w:
            for t in (w.login_task, w.scan_task, w.setup_task, w.req_task):
                if t:
                    t.cancel()

    def ensure_logins(self):
        for w in self.workers.values():
            if w.active and not w.insta.logged_in and not (w.login_task and not w.login_task.done()):
                w.login_task = self._spawn(self._login_loop(w))

    def unpause(self, username: str) -> bool:
        """Panelden "Molayı bitir": yorum/tarama molası ve hata sayaçları sıfırlanır."""
        w = self.workers.get(username)
        if w is None:
            return False
        w.paused_until = w.scan_paused_until = 0
        w.next_comment_at = 0
        w.comment_fails, w.feedback_hits, w.scan_fails = 0, [], 0
        w.last_error = w.comment_error = None
        w.wake.set()
        self.wake()
        return True

    def force_login(self, username: str | None = None):
        for w in self.workers.values():
            if username in (None, w.username) and w.active:
                w.insta.logged_in = False
                w.next_login_at = 0
                w.paused_until = 0
                w.login_wake.set()
        self.ensure_logins()

    def refresh_follows(self, username: str | None = None):
        for w in self.workers.values():
            if username in (None, w.username):
                w.force_follows = True
                w.wake.set()

    def provide_code(self, username: str | None, code: str) -> str | None:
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
                ok = await w.call(w.insta.login)
                err = None
            except Exception as e:  # noqa: BLE001
                log.exception("@%s giriş hatası", w.username)
                ok, err = False, e
            finally:
                w.logging_in = False
            if ok:
                w.login_failures, w.last_error = 0, None
                w.next_comment_at = time.time() + random.uniform(60, 240)
                if w.phone and self._phone_new(w.username):
                    if await self._adopt_phone_name(w):
                        return      # hesap yeni adıyla baştan kuruldu
                    w.next_comment_at = max(w.next_comment_at, time.time() + 300)
                await self.notify(f"✅ @{w.username} Instagram'a bağlandı.")
                w.wake.set()
                return
            if getattr(w.insta, "need_manual", False):
                # telefonda Instagram'a elle giriş bekleniyor: ekranı ara ara kontrol et, hata sayma
                w.next_login_at = time.time() + 90
                w.last_error = "📱 Telefonda Instagram'a elle giriş bekleniyor (panel → 📱 Ekran)"
                continue
            w.login_failures += 1
            minutes = min(30 * 2 ** (w.login_failures - 1), 240)
            if getattr(w.insta, "is_phone", False):
                minutes = min(minutes, 30)
            if err is not None and ("ClientNeedsUpgrade" in type(err).__name__ or "out of date" in str(err)):
                # Instagram bunu çok deneme yapan girişlere de verir: sık denemek engeli uzatır
                minutes = max(minutes, 180)
            w.next_login_at = time.time() + minutes * 60
            if (err is not None and getattr(w.insta, "is_phone", False) and w.login_failures <= 3
                    and any(k in str(err) for k in ("Emülatör kapandı", "Telefon açılmadı", "Telefon kapalı"))):
                w.next_login_at = time.time() + 60     # telefon açılamadıysa yarım saat bekleme, hemen tekrar aç
            if err is not None and getattr(w.insta, "is_phone", False):
                reason = f"📱 Telefon: {err}"
            elif err is not None and _limited(err):
                reason = "Instagram girişleri geçici olarak engelledi (429). Proxy'yi kontrol et."
            elif err is not None and "password" in str(err).lower():
                reason = "Kullanıcı adı veya şifre hatalı olabilir."
            elif err is not None and ("proxy" in str(err).lower() or isinstance(err, OSError)):
                reason = f"Proxy'ye bağlanılamadı: {err}"
            else:
                reason = _explain(err) if err else "Doğrulama kodu gelmedi."
            w.last_error = reason[:200]
            await self.notify(
                f"❌ @{w.username} giriş yapamadı.\n{reason}\n"
                f"⏳ {minutes} dk sonra tekrar denenecek (panelden hemen deneyebilirsin)."
            )

    # ---------- telefonla eklenen hesap: adı telefondan ----------
    def _phone_new(self, username: str) -> bool:
        row = self.db.ig_get(username)
        return bool(row is not None and "phone_new" in row.keys() and row["phone_new"])

    def rename_phone(self, old: str, new: str) -> str:
        """Telefon hesabını yeni kullanıcı adına taşır (telefon aynı kalır). Hata metni ya da boş."""
        row = self.db.ig_get(old)
        if row is None:
            return "Hesap bulunamadı"
        if new == old:
            self.db.ig_update(old, phone_new=0)
            return ""
        if self.db.ig_get(new) is not None:
            return (f"@{new} zaten hesap listesinde. Aynı hesap iki kez çalışmasın diye ad verilmedi: "
                    f"önce listedeki @{new} kaydını sil, sonra tekrar dene.")
        if not (row["phone_key"] if "phone_key" in row.keys() else ""):
            self.db.ig_update(old, phone_key=old)      # telefonun verisi eski ada bağlı kalsın
        self.db.rename_account(old, new)
        self.db.ig_update(new, phone_new=0)
        self.sync()
        return ""

    async def _adopt_phone_name(self, w: Worker) -> bool:
        """Telefonla eklenen hesapta Instagram'a girilince kullanıcı adını telefondan okuyup hesaba verir."""
        old = w.username
        try:
            name = await w.call(w.insta.own_username)
        except Exception as e:  # noqa: BLE001
            log.warning("@%s telefondan kullanıcı adı okunamadı: %s", old, e)
            w.last_error = "Kullanıcı adı telefondan okunamadı: panel → 📱 Ekran → ✏️ Kullanıcı adını yaz"
            await self.notify(f"⚠️ {old}: Instagram'a girildi ama kullanıcı adı telefondan okunamadı.\n"
                              f"Panel → bu hesap → 📱 Ekran → ✏️ Kullanıcı adını yaz.\nAyrıntı: {str(e)[:200]}")
            return False
        err = self.rename_phone(old, name)
        if err:
            w.last_error = err[:200]
            await self.notify(f"⚠️ {old}: {err}")
            return False
        # sync bu görevi (eski adın giriş döngüsü) iptal etti: bildirimi ayrı görevle gönder
        self._spawn(self.notify(f"✅ Telefonla eklenen hesap Instagram'a bağlandı: @{name}\n(geçici ad: {old})"))
        return True

    async def _on_limit(self, w: Worker, where: str, err: Exception | None = None):
        w.paused_until = time.time() + LIMIT_PAUSE
        w.slow = min(MAX_SLOW, w.slow * 2)
        detail = f"\nInstagram'ın cevabı: {_ig_message(err)}" if err is not None else ""
        w.last_error = f"Instagram kısıtladı ({where}), 1 saat mola" + (f" — {_ig_message(err)[:120]}" if err else "")
        await self.notify(
            f"🛑 @{w.username} Instagram tarafından kısıtlandı ({where}). 1 saat dinlenecek, "
            f"sonra tarama {w.slow:g} kat yavaş devam edecek. Diğer hesaplar çalışıyor.{detail}"
        )

    # ---------- gelen takip istekleri ----------
    async def _requests_loop(self, w: Worker):
        while self.workers.get(w.username) is w:
            if not (w.ready and self.working(w)):
                await asyncio.sleep(30)
                continue
            if w.phone and (time.time() < w.insta.manual_until or w.commenting):
                await asyncio.sleep(60)      # ekran panelden kullanılıyor ya da yorum atıyor
                continue
            try:
                w.requests, w.requests_more = await w.call(w.insta.pending_requests)
                w.requests_at = time.time()
            except asyncio.CancelledError:
                raise
            except Exception as e:  # noqa: BLE001
                if _limited(e):
                    await self._on_limit(w, "istek sayımı")
                else:
                    log.warning("@%s takip istekleri okunamadı: %s", w.username, e)
            # telefonda ekrana dokunarak okunduğu için daha seyrek (30 dk)
            await asyncio.sleep((PHONE_REQUESTS_EVERY if w.phone else REQUESTS_EVERY) + random.uniform(0, 120))

    # ---------- tarama ----------
    def _can_scan(self, w: Worker) -> bool:
        return (self.workers.get(w.username) is w and self.setting("running")
                and w.does_scan and w.ready and self.working(w) and self.comment_ready(w)
                and time.time() >= w.scan_paused_until)

    async def _scan_loop(self, w: Worker):
        while self.workers.get(w.username) is w:
            if not self._can_scan(w):
                row = self.db.ig_get(w.username)
                # "sadece yorum" hesabı taramaz ama takip listesi yine güncel olmalı (gizli hesaplara yorum için)
                stale = (row is not None and not w.does_scan and not w.phone and self.working(w) and self.comment_ready(w)
                         and self.setting("running")
                         and time.time() - (row["follows_synced"] or 0) > FOLLOW_REFRESH)
                if (w.force_follows or stale) and not w.phone and w.ready and self.workers.get(w.username) is w:
                    try:
                        if row is not None:
                            await self._refresh_follows(w, row)
                    except Exception as e:  # noqa: BLE001
                        log.warning("@%s takip yenilenemedi: %s", w.username, e)
                        w.force_follows = False
                await self._wsleep(w, 20)
                continue
            try:
                await self._scan_pass(w)
            except asyncio.CancelledError:
                raise
            except Exception as e:  # noqa: BLE001
                log.exception("@%s tarama hatası", w.username)
                if _limited(e):
                    await self._on_limit(w, "tarama")
                else:
                    w.last_error = _short(e)
                await self._wsleep(w, 60)
                continue
            finally:
                w.scanning = False
            if w.force_follows:
                continue
            rest = self.wset(w, "pass_rest_min") * 60 * w.slow
            await self._wsleep(w, rest + random.uniform(5, 20))

    async def _refresh_follows(self, w: Worker, row):
        manual, w.force_follows = w.force_follows, False
        users = await w.call(w.insta.following)
        first = not row["follows_synced"]
        old = len(self.db.follows_of(w.username))
        if not first and old and len(users) < old * 0.9:
            # Liste yarım gelmiş olabilir: bir kez daha çek, büyük olanı al
            log.warning("@%s takip listesi %d -> %d düştü, tekrar çekiliyor", w.username, old, len(users))
            await asyncio.sleep(random.uniform(20, 40))
            again = await w.call(w.insta.following)
            if len(again) > len(users):
                users = again
            if len(users) < old * 0.9:
                await self.notify(
                    f"⚠️ @{w.username} takip sayısı {old} → {len(users)} düştü.\n"
                    "Instagram uygulamasında bu hesabın takip sayısına bak. Orada da düştüyse "
                    "Instagram takipleri geri almış demektir (genelde hesap şüpheli bulununca olur). "
                    "Limiti düşürmen iyi olur.")
        self.db.set_follows(w.username, users)
        if first:
            await self.notify(f"👥 @{w.username} takip listesi alındı: {len(users)} hesap. Tarama başlıyor.")
        elif manual:
            await self.notify(f"👥 @{w.username} takip listesi yenilendi: {len(users)} hesap (önce {old}).")

    async def _scan_pass(self, w: Worker):
        row = self.db.ig_get(w.username)
        if row is None:
            return
        if w.force_follows or not row["follows_synced"] or time.time() - row["follows_synced"] > FOLLOW_REFRESH:
            await self._refresh_follows(w, row)
            await asyncio.sleep(random.uniform(2, 5))

        w.scanning = True
        reels = w.reels_mode
        targets: dict[str, object] = {}
        if w.scan_own:   # kendi takip ettikleri (izin verildiyse)
            await self._check_feed(w)
            targets.update((t["pk"], t) for t in self.db.follows_of(w.username))
        # kaynak profillerin takip ettiği gizli olmayan kişiler: Reels hesapları "Reels" kaynaklarını,
        # diğerleri "Post" kaynaklarını tarar (aynı moddaki hesaplar listeyi paylaşır)
        targets.update((t["pk"], t) for t in self.db.source_targets("reel" if reels else "post"))
        # "sadece yorum" hesaplarının takip ettiklerini aynı moddaki tarayan hesaplar onun yerine tarar
        for o in self.workers.values():
            if (o is not w and o.active and not o.does_scan and o.reels_mode == reels
                    and o.scan_own):
                targets.update((t["pk"], t) for t in self.db.follows_of(o.username))
        targets = list(targets.values())
        # En uzun süredir kontrol edilmeyenler önce: birden çok hesap listeyi kendiliğinden paylaşır,
        # her kişi mümkün olan en kısa aralıkla kontrol edilir (aynı dakikadakiler karışık sırada)
        random.shuffle(targets)
        targets.sort(key=lambda t: (t["last_checked"] or 0) // 60)
        w.scan_total, w.scan_pos = len(targets), 0
        w.pass_started = time.time()
        for t in targets:
            if not self._can_scan(w) or w.force_follows or w.reels_mode != reels:
                return
            w.scan_pos += 1
            fresh = self.db.target(t["pk"])
            if fresh is None or time.time() - (fresh["last_checked"] or 0) < SHARED_SKIP:
                continue
            try:
                await self._check_target(w, fresh)
                w.scan_fails = 0
            except Exception as e:  # noqa: BLE001
                if _limited(e):
                    await self._on_limit(w, "tarama")
                    return
                if not w.insta.logged_in:   # oturum düştü: kişinin suçu değil, giriş döngüsü devralır
                    log.info("@%s tarama durdu: oturum düştü", w.username)
                    return
                log.warning("@%s → @%s kontrol hatası: %s", w.username, fresh["username"], e)
                self._event("error")
                # "kontrol edildi" sayma: başka hesap bu kişiye hemen bakabilsin
                self.db.update_target(fresh["pk"], last_error=_short(e))
                w.scan_fails += 1
                if w.scan_fails >= SCAN_FAIL_STREAK:
                    await self._scan_blocked(w, e)
                    return
            await asyncio.sleep(self.wset(w, "scan_delay") * w.slow + random.uniform(0.2, 0.8))
        w.last_pass_at = time.time()
        w.last_pass_dur = int(w.last_pass_at - w.pass_started) if w.pass_started else 0
        log.info("@%s tarama turu bitti: %d kişi, %d dk sürdü", w.username, w.scan_total, w.last_pass_dur // 60)
        w.slow = max(1.0, w.slow * 0.8)   # sorunsuz tur: yavaş yavaş normal hıza dön

    async def _scan_blocked(self, w: Worker, err: Exception):
        """Hesap art arda hiçbir profili açamıyor: sorun kişilerde değil hesapta/IP'de. Taramayı durdur."""
        w.scan_fails = 0
        w.scan_paused_until = time.time() + SCAN_FAIL_PAUSE
        w.last_error = f"Profilleri açamıyor ({_ig_message(err) or _short(err)[:60]}), tarama 1 saat durdu"
        ip_hint = ("Bu hesap proxy'siz, sunucu IP'siyle çalışıyor; Instagram sunucu IP'lerini çok sık böyle kısıtlar. "
                   "Hesaba ayrı bir proxy ekle.\n" if not w.proxy else
                   "Proxy'si Instagram tarafından kısıtlanmış olabilir; başka proxy dene.\n")
        await self.notify(
            f"⚠️ @{w.username} art arda {SCAN_FAIL_STREAK} profili açamadı.\n"
            f"Instagram'ın cevabı: {_ig_message(err) or _short(err)}\n"
            "Bu, kişilerden değil hesaptan kaynaklanıyor: Instagram bu hesabın/IP'nin profil okumasını kısıtlamış.\n"
            + ip_hint +
            "Ayrıca telefondan hesaba girip “bu bendim” gibi bir onay isteniyorsa onayla.\n"
            "Bu hesabın taraması 1 saat durdu (yorum atmaya devam edebilir); diğer hesaplar listeyi taramaya devam ediyor.")

    async def _check_feed(self, w: Worker):
        try:
            medias = await w.call(w.insta.timeline)
        except Exception as e:  # noqa: BLE001
            if _limited(e):
                raise
            log.warning("@%s ana akış okunamadı: %s", w.username, e)
            return
        mine = self.db.follow_pks(w.username)
        now = time.time()
        for m in medias:
            window = self.kset("reel" if is_reel(m) else "post", "queue_max_min") * 60
            if m["user_pk"] not in mine or now - m["taken_at"] > window:
                continue   # ana akışta eski medya çok olur: geç bulunan sayılmaz, profil kontrolü sayar
            t = self.db.target(m["user_pk"])
            # last_pk henüz yoksa kişi ilk kez profil kontrolünde kaydedilecek
            if t and t["last_pk"] is not None and int(m["pk"]) > int(t["last_pk"]):
                self._wa_found(w, m, t)
                kind = self._wanted_kind(m, t["pk"])
                if kind:
                    self._register(m, t, w.username, kind)

    async def _check_target(self, w: Worker, t):
        medias = await w.call(w.insta.user_posts, t["pk"], t["username"] or "")
        now = int(time.time())
        self.db.update_target(t["pk"], last_checked=now, last_error=None)
        newest = max((int(m["pk"]) for m in medias), default=0)
        last = t["last_pk"]
        if last is None:
            # İlk kontrol: mevcut postları kaydet, sadece bundan SONRA atılanlara yorum yap
            self.db.update_target(t["pk"], last_pk=str(newest))
            return
        for m in sorted(medias, key=lambda x: int(x["pk"])):
            if int(m["pk"]) <= int(last):
                continue
            self._wa_found(w, m, t)
            kind = self._wanted_kind(m, t["pk"])
            if not kind:
                continue
            window = self.kset(kind, "queue_max_min") * 60
            if now - m["taken_at"] <= window:
                self._register(m, t, w.username, kind)
            elif now - m["taken_at"] <= 6 * 3600:
                # Yeni post ama kuyruk süresinden geç fark edildi: yorum atılmaz, panelde gösterilir
                if m["pk"] in self._late_seen:
                    continue
                self._late_seen = (self._late_seen | {m["pk"]}) if len(self._late_seen) < 2000 else {m["pk"]}
                self._event("late")
                log.info("@%s postu geç bulundu (%d dk önce atılmış, kuyruk süresi %d dk): atlandı",
                         t["username"], (now - m["taken_at"]) // 60, window // 60)
        if newest > int(last):
            self.db.update_target(t["pk"], last_pk=str(newest))

    def _reel_followers(self, target_pk: str) -> list[str]:
        """Bu kişiyi takip eden, Reels modu açık aktif hesaplar."""
        return [u for u in self.db.followers_of(target_pk)
                if u in self.workers and self.workers[u].active and self.workers[u].reels_mode
                and self.workers[u].does_comment]

    def _reel_commenters(self, target_pk: str) -> list[str]:
        """Bu reel'e yorum atabilecek hesaplar: takip eden Reels hesapları + (profil gizli değilse)
        "takip etmeden de yorum at" ayarı açık Reels hesapları."""
        out = self._reel_followers(target_pk)
        t = self.db.target(target_pk)
        if self.db.is_source_target(target_pk, "reel"):
            # Reels kaynağından gelen gizli olmayan profil: takip şartı yok, tüm Reels hesapları yorum atabilir
            return out + [u for u, w in self.workers.items()
                          if u not in out and w.active and w.reels_mode and w.does_comment]
        if t is not None and t["is_private"] == 0:
            out += [u for u, w in self.workers.items()
                    if u not in out and w.active and w.reels_mode and w.reels_any and w.does_comment]
        return out

    def _wanted_kind(self, m: dict, target_pk: str) -> str | None:
        """Bulunan medya kuyruğa girecek mi: 'post', 'reel' ya da None."""
        if is_reel(m):
            return "reel" if self._reel_commenters(target_pk) else None
        if not is_post(m):
            return None
        # Normal post: Reels modu kapalı bir hesap takip ediyorsa ya da kaynak profilden geliyorsa
        if any(self._post_commenter(u) for u in self.db.followers_of(target_pk)):
            return "post"
        if not any(self._post_commenter(u) for u in self.workers):
            return None   # yorum atacak hesap yok ("sadece tarama" hesapları yorum atmaz)
        if self.db.is_source_target(target_pk, "post"):
            return "post"
        # sadece "sadece tarama" hesabının takip ettiği kişi: profil açıksa başka hesap yorum atar
        t = self.db.target(target_pk)
        scanner = any(u in self.workers and self.workers[u].active and not self.workers[u].reels_mode
                      for u in self.db.followers_of(target_pk))
        return "post" if scanner and t is not None and t["is_private"] == 0 else None

    def _post_commenter(self, u: str) -> bool:
        w = self.workers.get(u)
        return bool(w and w.active and not w.reels_mode and w.does_comment)

    def _event(self, kind: str):
        now = time.time()
        self.scan_events = [e for e in self.scan_events if now - e[0] < 86400][-5000:] + [(now, kind)]

    def event_count(self, kind: str, within: int = 86400) -> int:
        now = time.time()
        return sum(1 for t, k in self.scan_events if k == kind and now - t < within)

    # ---------- WhatsApp bildirimi (CallMeBot) ----------
    WA_MAX_AGE = 3 * 3600    # bundan eski reels için bildirim atılmaz (geç bulunmuş sayılır)

    def _wa_found(self, w: Worker, m: dict, t):
        """"WhatsApp'a bildir" açık hesap yeni bir reels bulduysa bildirimi sıraya koy (yorum işinden bağımsız)."""
        if not w.wa_notify or not is_reel(m) or time.time() - (m.get("taken_at") or 0) > self.WA_MAX_AGE:
            return
        if not (self.tg_target() or (self.db.get("wa_phone") and self.db.get("wa_apikey"))):
            return
        if not self.db.wa_mark(m["pk"]):
            return      # bu reels için zaten gönderildi
        text = (f"🎬 Yeni reels bulundu: @{t['username'] or m.get('username') or '?'}\n"
                f"https://www.instagram.com/reel/{m['code']}/\n(@{w.username} buldu)")
        self._wa_queue.put_nowait(text)

    def tg_target(self) -> int:
        try:
            return int(self.db.get("tg_notify_id") or 0)
        except ValueError:
            return 0

    async def send_telegram(self, text: str) -> str:
        """Reels bildirimini ayarlardaki Telegram hesabına gönderir. Boş metin = gönderildi."""
        cid = self.tg_target()
        if not cid:
            return "Bildirim gidecek Telegram ID'si girilmemiş"
        if self.send_to is None:
            return "Telegram gönderimi hazır değil"
        try:
            await self.send_to(cid, text)
        except Exception as e:  # noqa: BLE001
            msg = str(e)
            if "chat not found" in msg.lower() or "forbidden" in msg.lower() or "blocked" in msg.lower():
                return ("Bu hesaba mesaj atılamıyor: o Telegram hesabından bota girip /start yazmış olmalı "
                        f"(ve botu engellememiş olmalı). [{msg[:80]}]")
            return f"Telegram'a gönderilemedi: {msg[:150]}"
        return ""

    def send_whatsapp(self, text: str) -> str:
        """Tek mesaj gönderir. Boş metin = gönderildi, değilse hata."""
        import requests
        phone, key = self.db.get("wa_phone") or "", self.db.get("wa_apikey") or ""
        if not phone or not key:
            return "WhatsApp numarası ve API anahtarı girilmemiş"
        try:
            r = requests.get("https://api.callmebot.com/whatsapp.php",
                             params={"phone": phone, "text": text, "apikey": key}, timeout=40)
        except requests.RequestException as e:
            return f"CallMeBot'a ulaşılamadı: {e}"[:200]
        body = r.text or ""
        low = body.lower()
        if r.status_code != 200 or "apikey is invalid" in low or "error" in low[:300] and "queued" not in low:
            msg = re.sub(r"<[^>]+>", " ", body)
            return f"CallMeBot hatası ({r.status_code}): {' '.join(msg.split())[:200]}"
        return ""

    async def _wa_loop(self):
        while True:
            text = await self._wa_queue.get()
            if self.tg_target():
                for attempt in range(3):
                    err = await self.send_telegram(text)
                    if not err:
                        break
                    log.warning("Telegram reels bildirimi gönderilemedi (%d. deneme): %s", attempt + 1, err)
                    await asyncio.sleep(20 * (attempt + 1))
            if self.db.get("wa_phone") and self.db.get("wa_apikey"):
                for attempt in range(3):
                    err = await asyncio.to_thread(self.send_whatsapp, text)
                    if not err:
                        break
                    log.warning("WhatsApp bildirimi gönderilemedi (%d. deneme): %s", attempt + 1, err)
                    await asyncio.sleep(30 * (attempt + 1))
                await asyncio.sleep(5)    # CallMeBot çok sık mesajı yavaşlatır: aralarına süre koy
            else:
                await asyncio.sleep(1)

    def _register(self, m: dict, t, found_by: str, kind: str = "post"):
        if self.db.add_post(m["pk"], m["id"], t["pk"], t["username"], m["code"], m["taken_at"], found_by, kind):
            log.info("Yeni %s: @%s %s (%s buldu)", "reels" if kind == "reel" else "post", t["username"], m["code"], found_by)
            self._event("found")
            self.wake()

    # ---------- gönderi / hikaye paylaşımı ----------
    def wake_shares(self):
        self._shares_wake.set()

    async def _shares_loop(self):
        while True:
            self._shares_wake.clear()
            try:
                await self._do_shares()
            except asyncio.CancelledError:
                raise
            except Exception:  # noqa: BLE001
                log.exception("Paylaşım hatası")
            try:
                await asyncio.wait_for(self._shares_wake.wait(), timeout=30)
            except asyncio.TimeoutError:
                pass

    def _cleanup_share_photo(self, path: str):
        if not any(r["photo"] == path for r in self.db.shares_pending()):
            Path(path).unlink(missing_ok=True)

    async def _do_shares(self):
        for sh in self.db.shares_pending():
            u = sh["username"]
            w = self.workers.get(u)
            if w is None:
                self.db.share_finish(sh["id"], "failed", "hesap panelde yok")
                continue
            if not (self.setting("running") and w.ready) or time.time() < self._share_next.get(u, 0):
                continue
            if w.phone and time.time() < w.insta.manual_until:
                continue          # ekran panelden kullanılıyor, sonra denenir
            src = Path(sh["photo"])
            if not src.exists():
                self.db.share_finish(sh["id"], "failed", "fotoğraf bulunamadı")
                continue
            kind = "gönderi" if sh["kind"] == "post" else "hikaye"
            dst = src.with_name(f"{src.stem}_{u}_{sh['id']}.jpg")
            seed = f"{u}-{sh['id']}"
            try:
                if sh["kind"] == "post":
                    await asyncio.to_thread(prepare_post, str(src), str(dst), seed)
                    code, media_pk = await w.call(w.insta.upload_post, str(dst), sh["caption"] or "")
                    result = f"https://www.instagram.com/p/{code}/" if code else ""
                else:
                    box = await asyncio.to_thread(prepare_story, str(src), str(dst), sh["text"] or "", seed,
                                                  sh["link"] or "", sh["text_size"] or "m",
                                                  sh["text_pos"] or "top", sh["link_pos"] or "bottom")
                    # Bot sayımlı bağlantı: hikayeye sunucunun kısa adresi konur, tıklayan gerçek linke yönlenir.
                    # Etiketteki yazı yine gerçek linkin adı olur.
                    link = sh["link"] or ""
                    if link and sh["token"] and os.getenv("WEBAPP_URL", "").strip():
                        link = f"{os.getenv('WEBAPP_URL').strip().rstrip('/')}/l/{sh['token']}"
                    if w.phone and sh["link"]:
                        # telefonda gerçek bağlantı çıkartması eklenir: resme çizilmiş olanı kaldır (yeri box'ta kalır)
                        await asyncio.to_thread(prepare_story, str(src), str(dst), sh["text"] or "", seed, "",
                                                sh["text_size"] or "m", sh["text_pos"] or "top",
                                                sh["link_pos"] or "bottom")
                    media_pk = await w.call(w.insta.upload_story, str(dst), link, box)
                    result = ""
            except Exception as e:  # noqa: BLE001
                if _limited(e):
                    await self._on_limit(w, kind)
                    continue                      # sırada kalır, mola bitince tekrar denenir
                log.warning("@%s %s paylaşılamadı: %s", u, kind, e)
                self.db.share_finish(sh["id"], "failed", _explain(e)[:200])
                self._cleanup_share_photo(sh["photo"])
                await self.notify(f"⚠️ @{u} {kind} paylaşamadı: {_explain(e)}")
                continue
            finally:
                dst.unlink(missing_ok=True)
            self.db.share_finish(sh["id"], "done", result, media_pk or "")
            self._cleanup_share_photo(sh["photo"])
            await self.notify(f"{'📸' if sh['kind'] == 'post' else '📖'} @{u} {kind} paylaştı."
                              + (f"\n{result}" if result else ""))
            self._share_next[u] = time.time() + random.uniform(60, 180)
            await asyncio.sleep(random.uniform(20, 60))   # hesaplar aynı anda paylaşmasın

    def refresh_stats(self, share_id: int):
        self._stats_force.add(share_id)
        self._stats_wake.set()

    async def _stats_loop(self):
        while True:
            self._stats_wake.clear()
            try:
                await self._update_stats()
            except asyncio.CancelledError:
                raise
            except Exception:  # noqa: BLE001
                log.exception("İstatistik hatası")
            try:
                await asyncio.wait_for(self._stats_wake.wait(), timeout=60)
            except asyncio.TimeoutError:
                pass

    async def _fill_missing_story_pks(self):
        """Eski sürümde kimliği kaydedilmemiş hikayeleri bul."""
        rows = self.db._q("SELECT * FROM shares WHERE status='done' AND kind='story' AND media_pk='' "
                          "AND done_at>=? AND stats_at<?", (int(time.time()) - 86400, int(time.time()) - 1800))
        for sh in rows:
            w = self.workers.get(sh["username"])
            if w and w.phone:
                self.db._q("UPDATE shares SET stats_at=? WHERE id=?", (int(time.time()), sh["id"]))
                continue
            if not (w and w.ready):
                continue
            try:
                pk = await w.call(w.insta.find_story_near, int(sh["done_at"] or sh["created_at"]))
            except Exception as e:  # noqa: BLE001
                log.info("@%s hikaye kimliği bulunamadı: %s", sh["username"], e)
                pk = ""
            if pk:
                self.db._q("UPDATE shares SET media_pk=? WHERE id=?", (pk, sh["id"]))
            else:
                self.db._q("UPDATE shares SET stats_at=? WHERE id=?", (int(time.time()), sh["id"]))

    async def _update_stats(self):
        await self._fill_missing_story_pks()
        now = time.time()
        for sh in self.db.shares_for_stats(STORY_STATS_AGE, POST_STATS_AGE):
            forced = sh["id"] in self._stats_force
            if not forced and now - (sh["stats_at"] or 0) < STATS_EVERY:
                continue
            w = self.workers.get(sh["username"])
            if w and w.phone:      # telefon paylaşımının kimliği yok, istatistik okunmaz
                self._stats_force.discard(sh["id"])
                continue
            if not (w and w.ready):
                continue
            self._stats_force.discard(sh["id"])
            try:
                if sh["kind"] == "story":
                    st = await w.call(w.insta.story_stats, sh["media_pk"])
                else:
                    st = await w.call(w.insta.post_stats, sh["media_pk"])
            except Exception as e:  # noqa: BLE001
                if _limited(e):
                    await self._on_limit(w, "istatistik")
                    continue
                log.info("@%s paylaşım istatistiği okunamadı: %s", sh["username"], e)
                st = {"error": _explain(e)[:120]}
            self.db.share_set_stats(sh["id"], json.dumps(st, ensure_ascii=False))
            await asyncio.sleep(random.uniform(1, 3))

    async def unshare(self, share_id: int) -> str | None:
        """Paylaşılan hikaye/gönderiyi Instagram'dan siler. Hata varsa açıklamasını döner."""
        sh = self.db.share_get(share_id)
        if sh is None:
            return "Paylaşım bulunamadı"
        if sh["status"] != "done":
            self.db.share_delete(share_id)
            return None
        w = self.workers.get(sh["username"])
        if w is None or not w.connected:
            return f"@{sh['username']} şu an bağlı değil, sonra tekrar dene"
        if w.phone:
            return "Telefon modundaki hesapta silme bottan yapılmıyor: “Ekranı aç”tan telefondan sil"
        try:
            pk = sh["media_pk"] or ""
            if sh["kind"] == "story":
                if not pk:
                    pk = await w.call(w.insta.find_story_near, int(sh["done_at"] or sh["created_at"]))
                if not pk:
                    return "Hikaye bulunamadı (24 saat geçmiş veya zaten silinmiş olabilir)"
                await w.call(w.insta.delete_story, pk)
            else:
                if not pk and sh["result"]:
                    code = sh["result"].rstrip("/").rsplit("/", 1)[-1]
                    pk = await w.call(w.insta.post_pk_from_code, code)
                if not pk:
                    return "Gönderi bulunamadı"
                await w.call(w.insta.delete_post, pk)
        except Exception as e:  # noqa: BLE001
            log.warning("@%s paylaşım silinemedi: %s", sh["username"], e)
            return f"Silinemedi: {_explain(e)}"
        self.db.share_finish(share_id, "deleted", sh["result"] or "", sh["media_pk"] or "")
        return None

    async def highlight(self, share_id: int, title: str) -> str | None:
        """Paylaşılan hikayeyi öne çıkanlara ekler. Hata varsa açıklamasını döner."""
        sh = self.db.share_get(share_id)
        if sh is None or sh["kind"] != "story" or sh["status"] != "done":
            return "Paylaşılmış hikaye bulunamadı"
        w = self.workers.get(sh["username"])
        if w is None or not w.connected:
            return f"@{sh['username']} şu an bağlı değil, sonra tekrar dene"
        if w.phone:
            return "Telefon modundaki hesapta öne çıkarma bottan yapılmıyor: “Ekranı aç”tan telefondan ekle"
        try:
            pk = sh["media_pk"] or ""
            if not pk:
                pk = await w.call(w.insta.find_story_near, int(sh["done_at"] or sh["created_at"]))
                if not pk:
                    return "Hikaye bulunamadı"
                self.db.share_update(share_id, media_pk=pk)
            how = await w.call(w.insta.add_to_highlight, pk, title)
        except Exception as e:  # noqa: BLE001
            log.warning("@%s öne çıkana eklenemedi: %s", sh["username"], e)
            return f"Öne çıkana eklenemedi: {_explain(e)}"
        self.db.share_update(share_id, highlight=title)
        log.info("@%s hikaye %s öne çıkana %s: %s", sh["username"], pk,
                 "eklendi" if how == "added" else "yeni oluşturuldu", title)
        return None

    # ---------- kaynak profiller ----------
    def refresh_source(self, username: str | None = None):
        for s in self.db.sources():
            if username in (None, s["username"]):
                self.db.source_update(s["username"], synced_at=0, last_error=None)
                self._source_retry.pop(s["username"], None)
        self.wake_sources()

    def wake_sources(self):
        self._sources_wake.set()

    async def _sources_loop(self):
        while True:
            self._sources_wake.clear()
            try:
                await self._sync_sources()
            except asyncio.CancelledError:
                raise
            except Exception:  # noqa: BLE001
                log.exception("Kaynak profil hatası")
            try:
                await asyncio.wait_for(self._sources_wake.wait(), timeout=60)
            except asyncio.TimeoutError:
                pass

    async def _sync_sources(self):
        now = time.time()
        for s in self.db.sources():
            u = s["username"]
            if not s["active"] or now - (s["synced_at"] or 0) < SOURCE_REFRESH:
                continue
            if now < self._source_retry.get(u, 0):
                continue
            ready = [w for w in self.workers.values() if w.ready and not w.phone and self.setting("running")]
            if not ready:
                return
            w = random.choice(ready)
            try:
                info = await w.call(w.insta.profile, u)
                if info["is_private"] and not any(info["pk"] in self.db.follow_pks(x.username)
                                                  for x in self.workers.values()):
                    raise ValueError("bu profil gizli; takip listesi görülemiyor")
                await asyncio.sleep(random.uniform(2, 5))
                users = await w.call(w.insta.following_of, info["pk"])
            except Exception as e:  # noqa: BLE001
                if _limited(e):
                    await self._on_limit(w, "kaynak profil")
                    self._source_retry[u] = time.time() + 600
                    continue
                msg = _explain(e) if not isinstance(e, ValueError) else str(e)
                self.db.source_update(u, last_error=msg[:200])
                self._source_retry[u] = time.time() + 1800
                if not s["last_error"]:
                    await self.notify(f"⚠️ Kaynak @{u} okunamadı: {msg}")
                continue
            first = not s["synced_at"] and not s["total"]
            self.db.source_update(u, pk=info["pk"])
            self.db.set_source_targets(u, users)
            pub = sum(1 for x in users if x[2] is False)
            log.info("Kaynak @%s: %d kişi, %d gizli olmayan (@%s okudu)", u, len(users), pub, w.username)
            if first or not s["total"]:
                await self.notify(f"📋 Kaynak @{u}: takip ettiği {len(users)} kişiden {pub} tanesi gizli değil, "
                                  "bunlar taranmaya başlıyor.")
            self.wake_all()
            await asyncio.sleep(random.uniform(5, 15))

    # ---------- dağıtım ----------
    def can_comment(self, w: Worker, limit: int) -> bool:
        if time.time() < getattr(w.insta, "manual_until", 0):
            return False    # telefon ekranı panelden kullanılıyor
        return (w.ready and not w.commenting and self.working(w) and self.comment_ready(w)
                and time.time() >= w.next_comment_at
                and self.db.count_since(3600, w.username) < limit)

    def rotation(self, followers: list[str], last: str | None) -> list[str]:
        """Takipçi hesapları sıraya koyar: son yorum atanın bir sonrakinden başlar."""
        order = [u for u in self.workers if u in followers]
        if last in order:
            i = order.index(last) + 1
            order = order[i:] + order[:i]
        return order

    async def run_forever(self):
        self.sync()
        self._spawn(self._sources_loop())
        self._spawn(self._wa_loop())
        self._spawn(self._shares_loop())
        self._spawn(self._stats_loop())
        while True:
            try:
                await self._check_idle_end()
                # Oturumu iş sırasında düşen (anlık tekrar girişi de başarısız olan) hesaplar için
                # giriş döngüsünü yeniden başlat; yoksa "Giriş yapılıyor"da takılı kalır
                self.ensure_logins()
                if self.setting("running"):
                    await self.dispatch()
            except Exception as e:  # noqa: BLE001
                log.exception("Dağıtım hatası")
                await self.notify(f"❗ Hata: {_short(e)}")
            await self._sleep(15)

    async def _check_idle_end(self):
        now = time.time()
        for w in list(self.workers.values()):
            if w.idle_until and now >= w.idle_until:
                w.idle_until = 0
                self.db.ig_update(w.username, idle_until=0)
                w.wake.set()
                await self.notify(f"▶️ @{w.username} bekletme süresi doldu, tekrar çalışmaya başladı.")

    def set_idle(self, username: str, hours: int) -> bool:
        """hours: 0 = bekletmeyi kaldır, -1 = süresiz, diğer = o kadar saat."""
        until = 0 if hours == 0 else (IDLE_FOREVER if hours < 0 else int(time.time() + hours * 3600))
        ok = self.db.ig_update(username, idle_until=until)
        w = self.workers.get(username)
        if w:
            w.idle_until = until
            w.wake.set()
        self.wake_all()
        return ok

    async def dispatch(self):
        for k in ("post", "reel"):
            self.db.expire_posts(self.kset(k, "queue_max_min") * 60, k)
        pending = self.db.pending_posts()
        live = {p["media_pk"] for p in pending}
        self.post_tried = {k: v for k, v in self.post_tried.items() if k in live}
        if not pending:
            return
        # Postlar normal havuzdan, reels'ler "Reels modu yorumları" havuzundan yorum alır
        has_pool = {k: bool(self.db.comments(k)) for k in ("post", "reel")}
        for k in ("post", "reel"):
            waiting = any((p["kind"] or "post") == k for p in pending)
            if waiting and not has_pool[k]:
                if k not in self._warned_empty:
                    self._warned_empty.add(k)
                    await self.notify("💬 Yeni postlar var ama yorum havuzu boş! Panelden yorum ekle." if k == "post" else
                                      "🎬 Yeni reels'ler var ama Reels yorum havuzu boş! Panelde Yorumlar → "
                                      "🎬 Reels modu yorumları kısmına yorum ekle.")
            elif has_pool[k]:
                self._warned_empty.discard(k)
        inflight: dict[str, int] = {}
        for p in pending:
            if p["media_pk"] in self.processing:
                inflight[p["target_pk"]] = inflight.get(p["target_pk"], 0) + 1
        for p in pending:
            if p["media_pk"] in self.processing or not has_pool[p["kind"] or "post"]:
                continue
            # Arka arkaya post atan kişi: 1 saatte en fazla `per_target` postuna yorum
            done = self.db.target_count_since(p["target_pk"], 3600) + inflight.get(p["target_pk"], 0)
            if done >= self.kset(p["kind"] or "post", "target_hourly_max"):
                continue
            tgt = self.db.target(p["target_pk"])
            if tgt is not None and (tgt["closed_until"] or 0) > time.time():
                self.db.finish_post(p["media_pk"], "skipped", error="Bu kişi yorumları kısıtlamış (24 saat atlanıyor)")
                continue
            if self.db.target_failed_since(p["target_pk"], 86400) >= TARGET_FAIL_SKIP:
                self.db.finish_post(p["media_pk"], "skipped",
                                    error="Bu kişinin postlarına yorum atılamıyor (yorumları kısıtlı olabilir)")
                continue
            target = self.db.target(p["target_pk"])
            if (p["kind"] or "post") == "reel":
                # reels: bu kişiyi takip eden Reels hesapları (+ profil açıksa "takip etmeden" ayarlı olanlar)
                followers = self._reel_commenters(p["target_pk"])
                if not followers:
                    self.db.finish_post(p["media_pk"], "skipped", error="Reels modu açık takip eden hesap yok")
                    continue
            else:
                if target and target["is_private"] == 0:
                    # gizli olmayan profil: takip etmeyen hesaplar da yorum atabilir
                    followers = [u for u in self.workers if self._post_commenter(u)]
                else:
                    followers = [u for u in self.db.followers_of(p["target_pk"]) if self._post_commenter(u)]
                if not followers:
                    self.db.finish_post(p["media_pk"], "skipped", error="Yorum atabilecek (takip eden) aktif hesap yok")
                    continue
            tried = self.post_tried.get(p["media_pk"], set())
            followers = [u for u in followers if u not in tried]
            if not followers:
                continue
            for u in self.rotation(followers, target["last_commenter"] if target else None):
                w = self.workers[u]
                if self.can_comment(w, self.wset(w, "hourly_limit")):
                    self.processing.add(p["media_pk"])
                    inflight[p["target_pk"]] = inflight.get(p["target_pk"], 0) + 1
                    w.commenting = True
                    self._spawn(self.comment_post(w, dict(p)))
                    break

    def wait_reason(self, p) -> str:
        """Paneldeki kuyruk için: bu post neden henüz yorum almadı (dispatch kurallarının özeti)."""
        kind = p["kind"] or "post"
        if p["media_pk"] in self.processing:
            return ""
        if not self.setting("running"):
            return "Bot durdurulmuş"
        if not self.db.comments(kind):
            return "Yorum havuzu boş" if kind == "post" else "Reels yorum havuzu boş"
        mx = self.kset(kind, "target_hourly_max")
        done = self.db.target_count_since(p["target_pk"], 3600)
        if done >= mx:
            return (f"Bu kişiye son 1 saatte {done} yorum atıldı (ayar: kişi başı saatte en fazla {mx}), "
                    f"süre dolunca sıradaki hesap alır")
        target = self.db.target(p["target_pk"])
        if kind == "reel":
            cands = self._reel_commenters(p["target_pk"])
        elif target and target["is_private"] == 0:
            cands = [u for u in self.workers if self._post_commenter(u)]
        else:
            cands = [u for u in self.db.followers_of(p["target_pk"]) if self._post_commenter(u)]
        tried = self.post_tried.get(p["media_pk"], set())
        if not cands:
            return "Bu kişiyi takip eden yorum hesabı yok"
        why: dict[str, int] = {}
        now = time.time()
        for u in cands:
            w = self.workers.get(u)
            if w is None:
                continue
            if u in tried:
                r = "denedi, hata aldı"
            elif not w.ready:
                r = "bağlı değil/dinleniyor"
            elif w.commenting:
                r = "başka yoruma yazıyor"
            elif now < getattr(w.insta, "manual_until", 0):
                r = "ekranı panelden kullanılıyor"
            elif not self.working(w):
                r = "molada"
            elif not self.comment_ready(w):
                r = "hazırlıkta"
            elif now < w.next_comment_at:
                r = "iki yorum arası bekliyor"
            elif self.db.count_since(3600, u) >= self.wset(w, "hourly_limit"):
                r = "saatlik limiti dolu"
            else:
                return "Hesap seçiliyor…"
            why[r] = why.get(r, 0) + 1
        return "Uygun hesap yok: " + ", ".join(f"{n} hesap {r}" for r, n in why.items())

    @staticmethod
    def pick_comment(pool: list[str], avoid: set[str]) -> str:
        cands = [c for c in pool if c not in avoid] or pool
        if not cands:
            raise ValueError("Yorum havuzu boş")
        return random.choice(cands)

    async def comment_post(self, w: Worker, p: dict):
        pk = p["media_pk"]
        link = f"https://www.instagram.com/p/{p['code']}/"
        try:
            await asyncio.sleep(random.uniform(3, 12))
            pool = [c["text"] for c in self.db.comments(p["kind"] or "post")]
            if not pool:
                return
            avoid = set(self.db.recent_comments_on_target(p["target_pk"], 5))
            last = self.db.last_comment_of(w.username)
            if last:
                avoid.add(last)
            text = self.pick_comment(pool, avoid)
            try:
                if w.phone:   # gerçek uygulamadan, ekrana dokunarak
                    await w.call(w.insta.comment_post, p["code"], p["kind"] or "post", text)
                else:
                    await w.call(w.insta.comment, p["media_id"], text)
            except Exception as e:  # noqa: BLE001
                if _post_closed(e):
                    # postun sahibi yorumları kısıtlamış: post düşer, kişi 24 saat atlanır, hesaba ceza yok
                    self.db.finish_post(pk, "skipped", w.username, "Postun sahibi yorumları kısıtlamış")
                    self.db.update_target(p["target_pk"], closed_until=int(time.time()) + 86400)
                    self.post_tried.pop(pk, None)
                    w.next_comment_at = time.time() + 60
                    log.info("@%s postunda yorumlar kısıtlı (%s), kişi 24 saat atlanacak", p["target"], p["code"])
                    return
                if _limited(e):
                    # post kuyrukta kalır, başka hesap alabilir
                    self.post_tried.setdefault(pk, set()).add(w.username)
                    now = time.time()
                    hard = isinstance(e, PleaseWaitFewMinutes) or "429" in str(e) or "please wait" in str(e).lower()
                    w.feedback_hits = [t for t in w.feedback_hits if now - t < 3600] + [now]
                    if hard or len(w.feedback_hits) >= 2:
                        w.feedback_hits = []
                        await self._on_limit(w, "yorum", e)
                    else:
                        # tek seferlik ret çoğu zaman o posta/yoruma özel: hesabı hemen dinlendirme
                        w.next_comment_at = now + 15 * 60
                        log.warning("@%s yorumu reddedildi (%s): %s", w.username, p["code"], _ig_message(e))
                        w.last_error = f"Bir yorum reddedildi, 15 dk sonra tekrar dener — {_ig_message(e)[:120]}"
                    return
                log.warning("@%s yorum hatası (%s): %s", w.username, p["code"], e)
                w.comment_error = f"Son yorum denemesi olmadı: {e}"[:400]
                w.next_comment_at = time.time() + 120
                # telefonun ekran sorunu (buton bulunamadı, yazılamadı...): Instagram engeli değil,
                # hesabı dinlendirme ve kişiyi "kısıtlı" sayma
                screen_err = bool(w.phone) and not any(k in str(e) for k in ("Post bulunamadı", "oturumu kapanmış"))
                if not screen_err:
                    w.comment_fails += 1
                tried = self.post_tried.setdefault(pk, set())
                tried.add(w.username)
                # başka bir hesap denesin; iki farklı hesap da atamazsa sorun posttadır, post düşer
                if len(tried) >= 2 or self.db.post_attempt(pk) >= 3:
                    self.db.finish_post(pk, "failed", w.username, ("📱 " if screen_err else "") + _short(e))
                    self.post_tried.pop(pk, None)
                    if len(tried) >= 2:   # hesapların suçu değil: art arda hata sayısına yazma
                        for u in tried:
                            if u in self.workers:
                                self.workers[u].comment_fails = max(0, self.workers[u].comment_fails - 1)
                    who = ", ".join(f"@{u}" for u in sorted(tried))
                    await self.notify(f"⚠️ @{p['target']} postuna yorum atılamadı ({who} denedi): "
                                      f"{_short(e)[:120]}\n{link}")
                if w.comment_fails >= COMMENT_FAIL_PAUSE:
                    w.comment_fails = 0
                    w.paused_until = time.time() + LIMIT_PAUSE
                    w.last_error = "Yorumlar art arda reddedildi, 1 saat mola"
                    await self.notify(
                        f"🛑 @{w.username} art arda {COMMENT_FAIL_PAUSE} yorumda hata aldı "
                        f"({_short(e)[:80]}). Instagram yorum engeli koymuş olabilir; hesap 1 saat dinlenecek.")
                return
            self.db.log_comment(pk, p["target_pk"], p["target"], p["code"], text, w.username)
            self.db.finish_post(pk, "done", w.username)
            w.comment_fails = 0
            w.comment_error = None
            self.post_tried.pop(pk, None)
            self.db.update_target(p["target_pk"], last_commenter=w.username)
            limit = max(1, self.wset(w, "hourly_limit"))
            w.next_comment_at = time.time() + (3600 / limit) * random.uniform(0.75, 1.25)
            if self.setting("notify_comments"):
                await self.notify(f"💬 @{w.username} → @{p['target']}: “{text}”\n{link}")
        finally:
            self.processing.discard(pk)
            w.commenting = False
            self.wake()
