"""Takip döngüsü: hesapları sırayla kontrol eder, yeni reels'e yorum atar."""
import asyncio
import logging
import random
import time
from datetime import datetime, timezone

from instagrapi.exceptions import (
    FeedbackRequired,
    PleaseWaitFewMinutes,
    UserNotFound,
)

from .db import DB
from .insta import Insta

log = logging.getLogger(__name__)

DEFAULTS = {
    "interval_min": 10,       # tur arası (dakika)
    "account_delay": 8,       # hesaplar arası bekleme (sn)
    "daily_limit": 40,        # 24 saatte en fazla yorum
    "running": 1,
}


def _utc(dt: datetime) -> datetime:
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt


class Monitor:
    def __init__(self, db: DB, insta: Insta, notify):
        self.db = db
        self.ig = insta
        self.notify = notify          # async def notify(text)
        self.last_round: float | None = None
        self.paused_until = 0.0
        self.login_failures = 0
        self.checking = False
        self.next_login_at = 0.0
        self._wake = asyncio.Event()

    # ---- ayarlar ----
    def setting(self, key) -> int:
        return int(self.db.get(key, DEFAULTS[key]))

    def wake(self):
        self._wake.set()

    # ---- ana döngü ----
    async def run_forever(self):
        while True:
            try:
                if not self.ig.logged_in:
                    if not await self._try_login():
                        continue

                if self.setting("running") and time.time() >= self.paused_until:
                    await self.check_all()
                    self.last_round = time.time()
            except Exception as e:  # noqa: BLE001
                log.exception("Döngü hatası")
                await self.notify(f"❗ Hata: {type(e).__name__}: {e}")
                if "login" in str(e).lower() or "challenge" in str(e).lower():
                    self.ig.logged_in = False

            # tur arası: biraz rastgelelik ekle ki bot gibi görünmesin
            base = self.setting("interval_min") * 60
            await self._sleep(base + random.randint(0, max(30, base // 5)))

    async def _try_login(self) -> bool:
        """Instagram'a giriş dener. Başarısızsa giderek artan sürelerle bekler
        (art arda deneme Instagram engelini uzatır)."""
        wait = self.next_login_at - time.time()
        if wait > 0:
            await self._sleep(wait)
            if self.next_login_at - time.time() > 0:
                return False  # /giris ile erken uyandırılmadıysa tekrar bekle
        await self.notify("🔑 Instagram'a giriş yapılıyor...")
        try:
            ok = await asyncio.to_thread(self.ig.login)
            err = None
        except Exception as e:  # noqa: BLE001
            log.exception("Instagram giriş hatası")
            ok, err = False, e
        if ok:
            self.login_failures = 0
            await self.notify("✅ Instagram girişi başarılı! Bot çalışıyor.")
            return True

        self.login_failures += 1
        minutes = min(30 * 2 ** (self.login_failures - 1), 240)  # 30, 60, 120, 240 dk
        self.next_login_at = time.time() + minutes * 60
        if isinstance(err, PleaseWaitFewMinutes) or "429" in str(err):
            reason = ("Instagram bu sunucudan gelen girişleri geçici olarak engelledi (çok fazla deneme / 429).\n"
                      "👉 Bu sürede Instagram uygulamasını aç, 'Bu sen miydin?' uyarısı varsa 'Evet, bendim' de.")
        elif err is not None and "password" in str(err).lower():
            reason = f"Kullanıcı adı veya şifre hatalı olabilir.\nDetay: {err}"
        else:
            reason = f"Detay: {type(err).__name__}: {err}" if err else "Doğrulama kodu gelmedi."
        await self.notify(
            f"❌ Instagram girişi başarısız.\n{reason}\n\n"
            f"⏳ {minutes} dakika sonra tekrar denenecek. Daha erken denemek için /giris"
        )
        return False

    def force_login(self):
        self.ig.logged_in = False
        self.next_login_at = 0
        self.wake()

    async def _sleep(self, seconds):
        self._wake.clear()
        try:
            await asyncio.wait_for(self._wake.wait(), timeout=seconds)
        except asyncio.TimeoutError:
            pass

    async def check_all(self):
        self.checking = True
        try:
            await self._check_all()
        finally:
            self.checking = False

    def _mark(self, username, error=None):
        self.db.update_account(
            username, last_checked=time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
            last_error=(str(error)[:200] if error else None),
        )

    async def _check_all(self):
        accounts = self.db.accounts(only_active=True)
        random.shuffle(accounts)
        for acc in accounts:
            if time.time() < self.paused_until:
                return
            try:
                await self.check_account(acc)
                self._mark(acc["username"])
            except UserNotFound:
                self._mark(acc["username"], "Hesap bulunamadı")
                self.db.update_account(acc["username"], active=0)
                await self.notify(f"🚫 @{acc['username']} bulunamadı, pasife alındı.")
            except (PleaseWaitFewMinutes, FeedbackRequired) as e:
                self.paused_until = time.time() + 60 * 60
                await self.notify(
                    "🛑 Instagram işlemleri kısıtladı (spam koruması). "
                    f"Bot 1 saat duraklatıldı.\nDetay: {e}"
                )
                return
            except Exception as e:  # noqa: BLE001
                self._mark(acc["username"], f"{type(e).__name__}: {e}")
                log.exception("Hesap kontrol hatası: %s", acc["username"])
                await self.notify(f"⚠️ @{acc['username']} kontrol edilemedi: {type(e).__name__}: {e}")
            await asyncio.sleep(self.setting("account_delay") + random.uniform(0, 4))

    async def check_account(self, acc):
        username = acc["username"]
        user_id = acc["user_id"]
        if not user_id:
            user_id = await asyncio.to_thread(self.ig.user_id, username)
            self.db.update_account(username, user_id=user_id)

        reels = await asyncio.to_thread(self.ig.latest_reels, user_id)
        if not reels:
            if acc["last_pk"] is None:
                self.db.update_account(username, last_pk="0")
            return

        newest_pk = str(reels[0].pk)
        last_pk = acc["last_pk"]

        if last_pk is None:
            # İlk kontrol: hesap listeye EKLENMEDEN ÖNCE atılan reels'lere yorum atma,
            # eklendikten sonra atılanlara at (ilk kontrol gecikse bile kaçmasın).
            added = datetime.strptime(acc["added_at"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
            new_reels = [m for m in reels if _utc(m.taken_at) > added]
            log.info("@%s ilk kontrol: %d yeni reels", username, len(new_reels))
        else:
            new_reels = [m for m in reels if int(m.pk) > int(last_pk)]
        if not new_reels:
            if last_pk is None:
                self.db.update_account(username, last_pk=newest_pk)
            return

        # Eskiden yeniye sırayla yorum at
        for media in reversed(new_reels):
            pk = str(media.pk)
            if self.db.was_commented(pk):
                continue
            if self.db.comment_count_since(24) >= self.setting("daily_limit"):
                await self.notify("📊 Günlük yorum limitine ulaşıldı, yeni reels'ler atlanıyor.")
                self.db.update_account(username, last_pk=newest_pk)
                return
            comments = self.db.comments()
            if not comments:
                await self.notify(
                    f"🎬 @{username} yeni reels attı ama yorum havuzu boş!\n"
                    f"https://www.instagram.com/reel/{media.code}/\n"
                    "Yorum eklemek için: /yorumekle Harika olmuş 🔥"
                )
                self.db.update_account(username, last_pk=pk)
                continue

            text = random.choice(comments)["text"]
            await asyncio.sleep(random.uniform(5, 20))  # anında değil, biraz bekle
            await asyncio.to_thread(self.ig.comment, media.id, text)
            self.db.mark_commented(pk, username, media.code, text)
            self.db.update_account(username, last_pk=pk)
            await self.notify(
                f"💬 @{username} yeni reels attı, yorum yapıldı!\n"
                f"Yorum: {text}\n"
                f"https://www.instagram.com/reel/{media.code}/"
            )

        self.db.update_account(username, last_pk=newest_pk)
