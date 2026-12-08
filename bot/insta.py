"""Instagram tarafı (instagrapi). Bu sınıftaki tüm metodlar senkron çalışır;
Telegram tarafı bunları asyncio.to_thread ile çağırır."""
import logging
import threading

import requests
from pathlib import Path
from typing import Callable, Optional

from instagrapi import Client
from instagrapi.extractors import extract_media_v1
from instagrapi.exceptions import (
    ChallengeRequired,
    LoginRequired,
    PleaseWaitFewMinutes,
    TwoFactorRequired,
)
from instagrapi.mixins.challenge import ChallengeChoice

from .devices import device_name, pick_device, used_models

log = logging.getLogger(__name__)

# instagrapi isteklerde ağ zaman aşımı kullanmıyor: proxy bağlantıyı yarıda bırakırsa
# istek sonsuza kadar bekler ve tüm bot takılır. Tüm isteklere varsayılan zaman aşımı ekle.
DEFAULT_TIMEOUT = (15, 45)  # (bağlanma, okuma) saniye
_orig_request = requests.Session.request


def _request_with_timeout(self, method, url, **kwargs):
    if kwargs.get("timeout") is None:
        kwargs["timeout"] = DEFAULT_TIMEOUT
    return _orig_request(self, method, url, **kwargs)


requests.Session.request = _request_with_timeout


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


LOGIN_DELAY = [0.2, 0.6]   # giriş adımları arası (sorunsuz giren diğer botla aynı)
WORK_DELAY = [1, 3]        # yorum vb. işlemler arası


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
        self.cl.delay_range = WORK_DELAY  # her istek arasına insan benzeri gecikme
        if proxy:
            self.cl.set_proxy(proxy)
        if not session_file.exists():
            # Yeni giriş: her hesaba farklı bir telefon. Kayıtlı oturumu olan (çalışan) hesabın
            # cihazı değiştirilmez; Instagram'a "yeni cihazdan giriş" gibi görünmesin.
            self.cl.set_device(pick_device(username, used_models(session_file.parent, username)))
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
        """Diğer (sorunsuz giren) botla aynı giriş akışı: kayıtlı oturum denenir; geçersizse
        aynı cihaz kimliği ve aynı telefonla temiz bir girişe geçilir."""
        self.cl.delay_range = LOGIN_DELAY
        try:
            return self._login()
        finally:
            self.cl.delay_range = WORK_DELAY

    def _clean_state(self):
        """Önceki (başarısız) denemeden kalan çerez/yetki bilgilerini siler; telefon ve cihaz kimliği aynı kalır."""
        old_uuids = self.cl.get_settings().get("uuids")
        device = dict(self.cl.device_settings or {})
        self.cl.set_settings({})
        if device:
            self.cl.set_device(device)      # aynı telefon
        if old_uuids:
            self.cl.set_uuids(old_uuids)    # aynı cihaz kimliği

    def _login(self) -> bool:
        if self.session_file.exists():
            try:
                self.cl.load_settings(self.session_file)
                self.cl.login(self.username, self.password)
                self.cl.account_info()  # oturum gerçekten çalışıyor mu?
                self._after_login()
                return True
            except Exception as e:  # noqa: BLE001
                if isinstance(e, (PleaseWaitFewMinutes, TwoFactorRequired)) or "429" in str(e) or isinstance(e, OSError):
                    raise  # geçici hata: oturumu silme, sonra tekrar dene
                log.warning("@%s kayıtlı oturum geçersiz, yeniden giriş: %s", self.username, e)

        if self.sessionid:
            # Tarayıcıdan alınan sessionid çerezi ile şifresiz giriş
            self.cl.login_by_sessionid(self.sessionid)
            self._after_login()
            return True

        self._clean_state()   # her şifreli giriş temiz bir oturumla başlasın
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

    def new_device(self):
        """Hesabı tamamen yeni bir telefona taşır: eski oturum silinir, yeni cihaz kimliği ve
        havuzdan (diğer hesapların ve şu anki telefonun dışında) yeni bir model seçilir."""
        import time as _t
        current = self.cl.device_settings.get("model", "")
        avoid = used_models(self.session_file.parent, self.username) | {current}
        proxy = self.cl.proxy
        self.cl = Client()
        self.cl.delay_range = WORK_DELAY
        if proxy:
            self.cl.set_proxy(proxy)
        self.cl.challenge_code_handler = self._challenge_code_handler
        self.cl.set_device(pick_device(self.username, avoid, salt=str(_t.time())))
        self.session_file.unlink(missing_ok=True)
        self.logged_in = False

    def device_name(self) -> str:
        return device_name(self.cl.device_settings)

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

    def latest_reels(self, user_id: str, amount: int = 12):
        """En yeni reels'leri döner (yeniden eskiye).

        instagrapi'nin user_clips'i 429/kısıtlama hatalarını yutup boş liste döndürüyor;
        bu yüzden isteği doğrudan atıyoruz ki kısıtlama fark edilsin.
        """
        def fetch():
            return self.cl.private_request(
                "clips/user/",
                data={"target_user_id": int(user_id), "max_id": "", "page_size": amount,
                      "include_feed_video": "true"},
            )
        data = self._relogin_on_fail(fetch)
        medias = [extract_media_v1(it["media"]) for it in data.get("items", []) if it.get("media")]
        return sorted(medias, key=lambda m: int(m.pk), reverse=True)

    def comment(self, media_id: str, text: str):
        result = self._relogin_on_fail(self.cl.media_comment, media_id, text)
        self.cl.dump_settings(self.session_file)
        return result

    # ---------- hesap yönetimi (profil, paylaşım) ----------
    def _save(self):
        try:
            self.cl.dump_settings(self.session_file)
        except Exception:  # noqa: BLE001
            pass

    def profile(self) -> dict:
        acc = self._relogin_on_fail(self.cl.account_info)
        info = {
            "username": acc.username,
            "full_name": acc.full_name or "",
            "biography": acc.biography or "",
            "external_url": acc.external_url or "",
            "pic": str(acc.profile_pic_url or ""),
            "is_private": bool(getattr(acc, "is_private", False)),
            "email": getattr(acc, "email", "") or "",
            "phone": getattr(acc, "phone_number", "") or "",
        }
        try:
            u = self._relogin_on_fail(self.cl.user_info, str(self.cl.user_id))
            info.update(followers=u.follower_count, following=u.following_count, posts=u.media_count,
                        pic=str(u.profile_pic_url_hd or u.profile_pic_url or info["pic"]))
        except Exception as e:  # noqa: BLE001
            log.info("@%s user_info alınamadı: %s", self.username, e)
        self._save()
        return info

    def highlights(self) -> list[dict]:
        items = self._relogin_on_fail(self.cl.user_highlights, str(self.cl.user_id))
        out = []
        for h in items:
            cover = ""
            try:
                cm = h.cover_media or {}
                cover = (cm.get("cropped_image_version") or {}).get("url", "")
            except Exception:  # noqa: BLE001
                pass
            out.append({"pk": str(h.pk), "title": h.title or "", "count": h.media_count or 0, "cover": cover})
        return out

    def stories(self) -> list[dict]:
        items = self._relogin_on_fail(self.cl.user_stories, str(self.cl.user_id))
        return [{"pk": str(st.pk), "video": st.media_type == 2, "thumb": str(st.thumbnail_url or ""),
                 "at": int(st.taken_at.timestamp()) if st.taken_at else 0}
                for st in sorted(items, key=lambda x: x.taken_at or 0, reverse=True)]

    def posts(self, amount: int = 60) -> list[dict]:
        items = self._relogin_on_fail(self.cl.user_medias_v1, str(self.cl.user_id), amount)
        out = []
        for m in items:
            thumb = str(m.thumbnail_url or "")
            if not thumb and m.resources:
                thumb = str(m.resources[0].thumbnail_url or "")
            kind = "album" if m.media_type == 8 else "reel" if m.product_type == "clips" else \
                "video" if m.media_type == 2 else "photo"
            out.append({"id": str(m.id), "code": m.code, "kind": kind, "thumb": thumb,
                        "at": int(m.taken_at.timestamp()) if m.taken_at else 0})
        return out

    def delete_post(self, media_id: str):
        if not self._relogin_on_fail(self.cl.media_delete, media_id):
            raise RuntimeError("Instagram gönderiyi silmedi")
        self._save()

    def delete_story(self, story_pk: str):
        if not self._relogin_on_fail(self.cl.story_delete, story_pk):
            raise RuntimeError("Instagram hikayeyi silmedi")
        self._save()

    def delete_highlight(self, highlight_pk: str):
        if not self._relogin_on_fail(self.cl.highlight_delete, highlight_pk):
            raise RuntimeError("Instagram öne çıkanı silmedi")
        self._save()

    # ---------- e-posta / telefon onayı ----------
    @staticmethod
    def _check_ok(res, what: str):
        if isinstance(res, dict) and res.get("status") not in (None, "ok"):
            raise RuntimeError(f"Instagram {what} reddetti: {res.get('message') or res}")
        return res

    def contact_send(self, kind: str, value: str):
        """E-postaya ya da telefona onay kodu gönderir."""
        if kind == "email":
            res = self._relogin_on_fail(self.cl.send_confirm_email, value)
        else:
            res = self._relogin_on_fail(self.cl.send_confirm_phone_number, value)
        self._save()
        return self._check_ok(res, "kod göndermeyi")

    def contact_confirm(self, kind: str, value: str, code: str):
        """Gelen kodla e-postayı / telefonu onaylar."""
        if kind == "email":
            res = self._relogin_on_fail(self.cl.confirm_email, value, code)
        else:
            res = self._relogin_on_fail(self.cl.confirm_phone_number, value, code, True)
        self._save()
        return self._check_ok(res, "kodu")

    @staticmethod
    def _needs_contact(e: Exception) -> bool:
        return "ContactPoint" in type(e).__name__ or "email or confirmed phone" in str(e)

    def _raw_profile(self) -> dict:
        """Instagram'ın düzenleme ekranına verdiği ham hesap bilgisi (telefon/e-posta dahil)."""
        return self._relogin_on_fail(lambda: self.cl.private_request("accounts/current_user/?edit=true"))["user"]

    def _edit_request(self, raw: dict, changes: dict):
        """Uygulamanın gönderdiği gibi profil düzenleme isteği.

        instagrapi'nin account_edit'i hesapta e-posta yoksa e-posta alanını BOŞ gönderiyor; Instagram
        bu yüzden telefon onaylı olsa bile "e-posta veya onaylı telefon gerekli" diyor. Burada sadece
        dolu alanlar gönderilir; kayıtlı telefon olduğu gibi kalır.
        """
        data = {
            "external_url": raw.get("external_url") or "",
            "username": raw.get("username") or self.username,
            "first_name": raw.get("full_name") or "",
            "biography": raw.get("biography") or "",
        }
        for key in ("phone_number", "email"):
            if raw.get(key):
                data[key] = raw[key]
        if raw.get("gender") not in (None, ""):
            data["gender"] = str(raw["gender"])
        data.update(changes)
        return self._relogin_on_fail(lambda: self.cl.private_request(
            "accounts/edit_profile/", self.cl.with_default_data(data)))

    def edit_profile(self, full_name=None, biography=None, external_url=None, username=None):
        """Sadece değişen alanları gönderir. Dönen değer: değişen alanların listesi."""
        raw = self._raw_profile()
        done = []

        if biography is not None and biography != (raw.get("biography") or ""):
            self._relogin_on_fail(self.cl.account_set_biography, biography)
            raw["biography"] = biography
            done.append("biyografi")

        changes = {}
        if full_name is not None and full_name != (raw.get("full_name") or ""):
            changes["first_name"] = full_name
        if username is not None and username != (raw.get("username") or self.username):
            changes["username"] = username
        if external_url is not None and external_url != (raw.get("external_url") or ""):
            changes["external_url"] = external_url

        if changes:
            try:
                self._edit_request(raw, changes)
            except Exception as e:  # noqa: BLE001
                if not self._needs_contact(e):
                    raise
                log.warning("@%s edit_profile reddedildi (telefon=%r, e-posta=%r): %s", self.username,
                            raw.get("phone_number"), raw.get("email"), e)
                failed = []
                if "first_name" in changes:
                    # Sadece ismi güncelleyen istek onaylı iletişim bilgisi istemez
                    self._relogin_on_fail(lambda: self.cl.private_request(
                        "accounts/update_profile_name/",
                        self.cl.with_default_data({"first_name": changes["first_name"]})))
                    done.append("ad soyad")
                failed = ["kullanıcı adı" if k == "username" else "bağlantı"
                          for k in changes if k in ("username", "external_url")]
                self._save()
                if failed:
                    phone = raw.get("phone_number") or "yok"
                    # Instagram'ın hesapta onay / güven ile ilgili alanları (neden reddettiğini anlamak için)
                    flags = {k: v for k, v in raw.items()
                             if any(t in k for t in ("confirm", "trust", "verif", "contact", "can_", "allowed"))
                             and isinstance(v, (bool, int, str)) and v not in ("", None)}
                    log.warning("@%s profil işaretleri: %s", self.username, flags)
                    msg = (f"{' ve '.join(failed).capitalize()} değiştirilemedi. Instagram'ın cevabı: {str(e)[:150]} "
                           f"(Instagram'ın gördüğü telefon: {phone}, e-posta: {raw.get('email') or 'yok'})"
                           + (f" Hesap işaretleri: {flags}" if flags else ""))
                    if done:
                        msg = f"{', '.join(done).capitalize()} kaydedildi. " + msg
                    raise RuntimeError(msg) from e
                return done
            if "username" in changes:
                self._renamed(username)
            done += [{"first_name": "ad soyad", "username": "kullanıcı adı", "external_url": "bağlantı"}[k]
                     for k in changes]
        self._save()
        return done

    def _renamed(self, new: str):
        """Kullanıcı adı değişti: istemciyi ve oturum dosyasını yeni ada taşı."""
        old_file = self.session_file
        self.username = new
        self.cl.username = new
        self.session_file = old_file.with_name(f"{new}.json")
        self._save()
        if old_file != self.session_file:
            old_file.unlink(missing_ok=True)

    def change_picture(self, path: Path):
        self._relogin_on_fail(self.cl.account_change_picture, path)
        self._save()

    def upload_reel(self, path: Path, caption: str, thumbnail: Path) -> str:
        media = self._relogin_on_fail(self.cl.clip_upload, path, caption, thumbnail=thumbnail)
        self._save()
        return media.code

    def upload_photo(self, path: Path, caption: str) -> str:
        media = self._relogin_on_fail(self.cl.photo_upload, path, caption)
        self._save()
        return media.code

    def upload_story(self, path: Path, *, video: bool, thumbnail: Path | None = None, link: str = "",
                     link_box: dict | None = None, highlight_pk: str = "", highlight_title: str = "") -> dict:
        from instagrapi.types import StoryLink
        box = link_box or {"x": 0.5, "y": 0.8, "width": 0.5, "height": 0.05}
        links = [StoryLink(webUri=link, **box)] if link else []
        if video:
            story = self._relogin_on_fail(self.cl.video_upload_to_story, path, "", thumbnail=thumbnail,
                                          links=links)
        else:
            story = self._relogin_on_fail(self.cl.photo_upload_to_story, path, "", links=links,
                                          resize_mode="fit")
        self._save()
        result = {"story": str(story.pk), "highlight": None}
        story_id = str(story.id or f"{story.pk}_{self.cl.user_id}")
        try:
            if highlight_pk:
                self.cl.highlight_add_stories(highlight_pk, [story_id])
                result["highlight"] = "eklendi"
            elif highlight_title:
                self.cl.highlight_create(highlight_title[:30], [str(story.pk)])
                result["highlight"] = "oluşturuldu"
        except Exception as e:  # noqa: BLE001  (hikaye paylaşıldı, sadece öne çıkan başarısız)
            log.warning("@%s öne çıkan hatası: %s", self.username, e)
            result["highlight_error"] = str(e)[:200]
        self._save()
        return result
