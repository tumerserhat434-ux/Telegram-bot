"""Instagram tarafı (instagrapi). Bu sınıftaki tüm metodlar senkron çalışır;
Telegram tarafı bunları asyncio.to_thread ile çağırır."""
import logging
import threading
from pathlib import Path
from typing import Callable, Optional

from instagrapi import Client
from instagrapi.exceptions import (
    ChallengeRequired,
    LoginRequired,
    PleaseWaitFewMinutes,
    TwoFactorRequired,
)
from instagrapi.mixins.challenge import ChallengeChoice

log = logging.getLogger(__name__)


class CodeWaiter:
    """Panelden ya da /kod ile gelecek doğrulama kodunu bekler."""

    def __init__(self):
        self._event = threading.Event()
        self._code: Optional[str] = None
        self.waiting = False

    def provide(self, code: str) -> bool:
        if not self.waiting:
            return False
        self._code = code.strip()
        self._event.set()
        return True

    def wait(self, timeout=300) -> Optional[str]:
        self._event.clear()
        self._code = None
        self.waiting = True
        try:
            self._event.wait(timeout)
            return self._code
        finally:
            self.waiting = False


class Insta:
    def __init__(self, username: str, password: str, session_file: Path,
                 notify: Callable[[str], None], proxy: str = "", sessionid: str = ""):
        self.username = username
        self.password = password
        self.session_file = session_file
        self.notify = notify  # thread-safe Telegram bildirim fonksiyonu
        self.sessionid = sessionid.strip()
        self.codes = CodeWaiter()
        self.cl = Client()
        self.cl.delay_range = [1, 3]  # her istek arasına insan benzeri gecikme
        if proxy:
            self.cl.set_proxy(proxy)
        self.cl.challenge_code_handler = self._challenge_code_handler
        self.logged_in = False
        self._user_id_cache: dict[str, str] = {}

    # ---------- login ----------
    def _challenge_code_handler(self, username, choice):
        where = "e-posta" if choice == ChallengeChoice.EMAIL else "SMS"
        self.notify(
            f"⚠️ @{self.username}: Instagram güvenlik doğrulaması istiyor ({where}).\n"
            f"Gelen kodu 5 dakika içinde panelden gir ya da gönder: /kod {self.username} 123456"
        )
        code = self.codes.wait()
        if not code:
            self.notify(f"⏰ @{self.username}: kod gelmedi, giriş iptal edildi.")
            return False
        return code

    def login(self) -> bool:
        if self.session_file.exists():
            try:
                self.cl.load_settings(self.session_file)
                self.cl.login(self.username, self.password)
                self.cl.account_info()  # oturum gerçekten çalışıyor mu?
                self._after_login()
                return True
            except Exception as e:  # noqa: BLE001
                if isinstance(e, PleaseWaitFewMinutes) or "429" in str(e) or isinstance(e, OSError):
                    raise  # geçici hata: oturumu silme, sonra tekrar dene
                log.warning("Kayıtlı oturum geçersiz, yeniden giriş: %s", e)
                old_uuids = self.cl.get_settings().get("uuids")
                self.cl.set_settings({})
                if old_uuids:
                    self.cl.set_uuids(old_uuids)  # aynı "cihaz" gibi görünmek için

        if self.sessionid:
            # Tarayıcıdan alınan sessionid çerezi ile şifresiz giriş (engel riskini azaltır)
            self.cl.login_by_sessionid(self.sessionid)
            self._after_login()
            return True

        try:
            self.cl.login(self.username, self.password)
        except TwoFactorRequired:
            self.notify(
                f"🔐 @{self.username}: iki adımlı doğrulama kodu gerekli.\n"
                f"Kodu panelden gir ya da gönder: /kod {self.username} 123456"
            )
            code = self.codes.wait()
            if not code:
                self.notify(f"⏰ @{self.username}: kod gelmedi, giriş iptal edildi.")
                return False
            self.cl.login(self.username, self.password, verification_code=code)
        self._after_login()
        return True

    def _after_login(self):
        self.session_file.parent.mkdir(parents=True, exist_ok=True)
        self.cl.dump_settings(self.session_file)
        self.logged_in = True

    def _relogin_on_fail(self, fn, *args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (LoginRequired, ChallengeRequired):
            log.info("Oturum düştü, tekrar giriş yapılıyor")
            self.logged_in = False
            self.login()
            return fn(*args, **kwargs)

    # ---------- işlemler ----------
    def user_id(self, username: str) -> str:
        if username not in self._user_id_cache:
            self._user_id_cache[username] = str(
                self._relogin_on_fail(self.cl.user_id_from_username, username)
            )
        return self._user_id_cache[username]

    def latest_reels(self, user_id: str, amount: int = 6):
        """En yeni reels'leri döner (yeniden eskiye)."""
        medias = self._relogin_on_fail(self.cl.user_clips, user_id, amount)
        return sorted(medias, key=lambda m: int(m.pk), reverse=True)

    def comment(self, media_id: str, text: str):
        result = self._relogin_on_fail(self.cl.media_comment, media_id, text)
        self.cl.dump_settings(self.session_file)
        return result
