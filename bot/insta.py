"""Instagram tarafı (instagrapi). Bu sınıftaki tüm metodlar senkron çalışır;
motor bunları asyncio.to_thread ile çağırır."""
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

PHOTO, VIDEO, ALBUM = 1, 2, 8


def raw_media(item: dict) -> Optional[dict]:
    """Instagram'ın ham medya kaydından ihtiyacımız olan alanları çıkarır."""
    try:
        user = item.get("user") or item.get("owner") or {}
        return {
            "pk": str(item["pk"]),
            "id": str(item.get("id") or f"{item['pk']}_{user.get('pk')}"),
            "code": item.get("code", ""),
            "media_type": int(item.get("media_type", 0)),
            "product_type": item.get("product_type", ""),
            "taken_at": int(item.get("taken_at", 0)),
            "user_pk": str(user.get("pk") or user.get("id") or ""),
            "username": user.get("username", ""),
            "is_ad": bool(item.get("injected") or item.get("ad_id") or item.get("is_paid_partnership_ad")),
        }
    except (KeyError, TypeError, ValueError):
        return None


def is_post(m: dict) -> bool:
    """Sadece normal postlar: fotoğraf ve carousel. Reels/video hariç."""
    return m["media_type"] in (PHOTO, ALBUM) and m["product_type"] != "clips"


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
        self.cl.delay_range = [0.2, 0.6]  # her istek arasına küçük, insan benzeri gecikme
        if proxy:
            self.cl.set_proxy(proxy)
        self.cl.challenge_code_handler = self._challenge_code_handler
        self.logged_in = False

    # ---------- giriş ----------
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

    def _call(self, fn, *args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (LoginRequired, ChallengeRequired):
            log.info("@%s oturumu düştü, tekrar giriş yapılıyor", self.username)
            self.logged_in = False
            if not self.login():
                raise
            return fn(*args, **kwargs)

    # ---------- işlemler ----------
    def following(self) -> list[tuple[str, str]]:
        """Bu hesabın takip ettiği kişiler: [(pk, username)]"""
        users = self._call(self.cl.user_following_v1, str(self.cl.user_id), 0)
        return [(str(u.pk), u.username.lower()) for u in users]

    def following_of(self, user_pk: str) -> list[tuple[str, str]]:
        users = self._call(self.cl.user_following_v1, str(user_pk), 0)
        return [(str(u.pk), u.username.lower()) for u in users]

    def user_pk(self, username: str) -> str:
        return str(self._call(self.cl.user_id_from_username, username))

    def my_pk(self) -> str:
        return str(self.cl.user_id)

    def follow(self, user_pk: str):
        return self._call(self.cl.user_follow, str(user_pk))

    def change_picture(self, path: str):
        return self._call(self.cl.account_change_picture, Path(path))

    def edit_profile(self, **fields):
        res = self._call(self.cl.account_edit, **fields)
        self.cl.dump_settings(self.session_file)
        return res

    def set_bio(self, bio: str):
        """Biyografi ayrı istekle gider; onaylı e-posta/telefon gerektirmez."""
        return self._call(self.cl.account_set_biography, bio)

    def set_full_name(self, full_name: str):
        try:
            return self.edit_profile(full_name=full_name)
        except Exception as e:  # noqa: BLE001
            if "ContactPoint" not in type(e).__name__ and "email or confirmed phone" not in str(e):
                raise
            # Onaylı e-posta/telefon yoksa uygulamanın sadece isim güncelleyen isteğini dene
            def fallback():
                return self.cl.private_request(
                    "accounts/update_profile_name/",
                    self.cl.with_default_data({"first_name": full_name}),
                )
            try:
                return self._call(fallback)
            except Exception:  # noqa: BLE001
                raise e

    def set_private(self):
        return self._call(self.cl.account_set_private)

    def pending_requests(self, max_pages: int = 40) -> tuple[int, bool]:
        """Hesaba gelen, onay bekleyen takip isteği sayısı. (sayı, daha_fazlası_var_mı)

        Instagram tek seferde en fazla ~200 istek döner. Devamı için next_max_id
        gelmezse son kişinin kimliğiyle bir sonraki sayfa istenir; yeni kişi gelmezse durulur.
        """
        def fetch():
            seen: set[str] = set()
            max_id, truncated = None, False
            for _ in range(max_pages):
                params = {"max_id": max_id} if max_id else {}
                res = self.cl.private_request("friendships/pending/", params=params)
                users = res.get("users", []) or []
                pks = [str(u.get("pk") or u.get("pk_id") or u.get("id") or "") for u in users]
                new = [pk for pk in pks if pk and pk not in seen]
                if not new:
                    # devamı alınamadı; Instagram listenin uzun olduğunu söylediyse "fazlası var"
                    return len(seen), truncated
                seen.update(new)
                truncated = bool(res.get("big_list")) or bool(res.get("next_max_id"))
                if not truncated:
                    return len(seen), False
                max_id = res.get("next_max_id") or new[-1]
            return len(seen), True
        return self._call(fetch)

    def user_posts(self, user_pk: str, amount: int = 12) -> list[dict]:
        """Kişinin profilindeki en yeni medyalar (tek istek)."""
        def fetch():
            res = self.cl.private_request(
                f"feed/user/{user_pk}/",
                params={"count": amount, "rank_token": self.cl.rank_token, "ranked_content": "true"},
            )
            return res.get("items", [])
        items = self._call(fetch)
        return [m for m in (raw_media(i) for i in items) if m]

    def timeline(self) -> list[dict]:
        """Ana akışı yeniler (tek istek) ve içindeki medyaları döner."""
        res = self._call(self.cl.get_timeline_feed, "pull_to_refresh")
        out = []
        for it in res.get("feed_items", []) or []:
            item = it.get("media_or_ad") if isinstance(it, dict) else None
            m = raw_media(item) if item else None
            if m and not m["is_ad"]:
                out.append(m)
        return out

    def comment(self, media_id: str, text: str):
        result = self._call(self.cl.media_comment, media_id, text)
        self.cl.dump_settings(self.session_file)
        return result
