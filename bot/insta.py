"""Instagram tarafı (instagrapi, şifreyle giriş). Metodlar senkron çalışır;
engine bunları asyncio.to_thread ile ve tek tek (aynı anda tek işlem) çağırır."""
import logging
import threading
from pathlib import Path
from typing import Callable, Optional

import requests
from instagrapi import Client
from instagrapi.extractors import extract_track
from instagrapi.types import StoryLink, Track
from instagrapi.exceptions import (
    AccountSuspended,
    BadPassword,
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


class SessionInvalid(Exception):
    """Sessionid geçersiz / süresi dolmuş ya da başka hesaba ait."""


def clean_sessionid(raw: str) -> str:
    """Tarayıcıdan kopyalanan sessionid'yi temizler (tüm çerez satırı yapıştırılsa bile)."""
    import re
    from urllib.parse import unquote
    raw = (raw or "").strip().strip('"').strip("'")
    m = re.search(r"sessionid=([^;\s]+)", raw)
    if m:
        raw = m.group(1)
    return unquote(raw).strip()


def explain(e: Exception) -> str:
    """Instagram hatalarını anlaşılır Türkçeye çevirir."""
    s = str(e)
    if isinstance(e, SessionInvalid) or type(e) is RuntimeError:
        return s
    if isinstance(e, BadPassword) or "password" in s.lower() and "incorrect" in s.lower():
        return "Şifre yanlış"
    if "user is inactive" in s.lower():
        return ("Instagram bu hesabı 'aktif değil' sayıyor, paylaşıma izin vermiyor: Instagram uygulamasından "
                "hesaba gir, kapatılmış/askıya alınmış mı ya da doğrulama istiyor mu bak")
    if isinstance(e, AccountSuspended) or "suspended" in s.lower():
        return "Instagram hesabı askıya aldı: Instagram uygulamasından hesaba gir, ne istediğine bak (itiraz / doğrulama)"
    if isinstance(e, PleaseWaitFewMinutes) or "wait a few minutes" in s.lower():
        return "Instagram 'birkaç dakika bekle' dedi, çok sık işlem"
    if isinstance(e, ChallengeRequired) or "challenge" in s.lower() or "checkpoint" in s.lower():
        return "Instagram doğrulama istiyor: uygulamadan 'Bu bendim' de, sonra tekrar giriş yap"
    if isinstance(e, LoginRequired):
        return "Oturum düştü, tekrar giriş gerekiyor"
    if "feedback_required" in s:
        return "Instagram işlemi geçici olarak engelledi (feedback_required), bir süre bekle"
    if "ProxyError" in s or "407" in s:
        return "Proxy'ye bağlanılamadı"
    return f"{type(e).__name__}: {s[:160]}"


class Insta:
    def __init__(self, username: str, password: str, session_file: Path,
                 notify: Callable[[str], None], proxy: str = "", sessionid: str = ""):
        self.username = username
        self.password = password
        self.sessionid = sessionid
        self.sessionid_new = bool(sessionid)  # yeni girildiyse önce onunla gir
        self.session_file = session_file
        self.notify = notify
        self.codes = CodeWaiter()
        self.cl = Client()
        self.cl.delay_range = [1, 3]
        # Türkiye'den kullanılan bir telefon gibi: dil, ülke, saat dilimi
        self.cl.set_locale("tr_TR")
        self.cl.set_country("TR")
        self.cl.set_country_code(90)
        self.cl.set_timezone_offset(3 * 3600)
        if proxy:
            self.cl.set_proxy(proxy)
        self.cl.challenge_code_handler = self._challenge_code_handler
        self.logged_in = False

    def set_proxy(self, proxy: str):
        self.cl.set_proxy(proxy or None)
        if not proxy:
            self.cl.proxy = None

    # ---------- giriş ----------
    def _challenge_code_handler(self, username, choice):
        where = "e-posta" if choice == ChallengeChoice.EMAIL else "SMS"
        self.notify(
            f"⚠️ @{self.username}: Instagram güvenlik kodu istiyor ({where}).\n"
            f"Gelen kodu 5 dakika içinde panelden gir ya da yaz: /kod {self.username} 123456"
        )
        code = self.codes.wait()
        if not code:
            self.notify(f"⏰ @{self.username}: kod gelmedi, giriş iptal edildi.")
            return False
        return code

    def login(self) -> bool:
        """Kayıtlı oturum ve cihaz bilgisi korunur: hep aynı telefondan giriyormuş gibi görünür."""
        if self.session_file.exists():
            try:
                self.cl.load_settings(self.session_file)
            except Exception as e:  # noqa: BLE001
                log.warning("@%s oturum dosyası okunamadı: %s", self.username, e)
        self.cl.relogin_attempt = 0
        if self.sessionid and (self.sessionid_new or not self.session_file.exists() or not self.password):
            if self._login_sessionid():
                return True
        if not self.password:
            raise SessionInvalid("Sessionid geçersiz ya da süresi dolmuş: panelden yeni sessionid gir (ya da şifre ekle)")
        try:
            self.cl.login(self.username, self.password)
        except TwoFactorRequired:
            self.notify(
                f"🔐 @{self.username}: iki adımlı doğrulama kodu gerekli.\n"
                f"Kodu panelden gir ya da yaz: /kod {self.username} 123456"
            )
            code = self.codes.wait()
            if not code:
                self.notify(f"⏰ @{self.username}: kod gelmedi, giriş iptal edildi.")
                return False
            self.cl.login(self.username, self.password, verification_code=code)
        self._save()
        self.logged_in = True
        return True

    def _login_sessionid(self) -> bool:
        """Önce kayıtlı oturum hâlâ geçerli mi bakar, değilse sessionid ile girer."""
        if not self.sessionid_new and self.session_file.exists():
            try:
                self.cl.account_info()
                self.logged_in = True
                return True
            except Exception:  # noqa: BLE001
                pass
        try:
            self.cl.login_by_sessionid(self.sessionid)
        except AssertionError:
            raise SessionInvalid("Sessionid hatalı görünüyor: rakamla başlayan uzun değeri tam kopyala")
        except Exception as e:  # noqa: BLE001
            if not self.password:
                raise SessionInvalid(f"Sessionid ile girilemedi (süresi dolmuş olabilir): {explain(e)}")
            log.warning("@%s sessionid ile girilemedi, şifre denenecek: %s", self.username, e)
            return False
        got = (self.cl.username or "").lower()
        if got and got != self.username.lower():
            raise SessionInvalid(f"Bu sessionid @{got} hesabına ait, @{self.username} değil")
        self.sessionid_new = False
        self._save()
        self.logged_in = True
        return True

    def _save(self):
        self.session_file.parent.mkdir(parents=True, exist_ok=True)
        self.cl.dump_settings(self.session_file)

    def _call(self, fn, *args, **kwargs):
        """Oturum düşmüşse bir kez yeniden girip tekrar dener."""
        try:
            result = fn(*args, **kwargs)
        except LoginRequired:
            log.info("@%s oturum düştü, tekrar giriliyor", self.username)
            self.logged_in = False
            self.login()
            result = fn(*args, **kwargs)
        self._save()
        return result

    # ---------- paylaşım ----------
    def upload_reel(self, video: Path, caption: str, thumb: Optional[Path], extra_data: Optional[dict] = None):
        return self._call(self.cl.clip_upload, Path(video), caption, thumbnail=Path(thumb) if thumb else None,
                          extra_data=extra_data or {})

    def prepare_music(self, video: Path, track: dict, orig_volume: float, work_dir: Path) -> tuple[Path, dict]:
        """Müziği videoya karıştırır (Instagram'a henüz bir şey gönderilmez).

        Dönen extra_data ile şarkı, Instagram'ın kendi müzik kütüphanesindeki şarkı olarak
        işaretlenir: Reels'in altında şarkı adı görünür, o sesin sayfasından da keşfedilir.
        """
        from .media import mix_music, probe
        t = Track(**track)
        duration = min(probe(Path(video))["duration"], (t.duration_in_ms or 0) / 1000 or 9999)
        start_ms = (t.highlight_start_times_in_ms or [0])[0]
        if start_ms + duration * 1000 > t.duration_in_ms:
            start_ms = max(0, int(t.duration_in_ms - duration * 1000))
        audio = work_dir / f"track_{t.audio_cluster_id}.m4a"
        mixed = work_dir / f"{Path(video).stem}.music.mp4"
        try:
            self._download(str(t.progressive_download_url or t.fast_start_progressive_download_url or t.uri), audio)
            mix_music(Path(video), audio, mixed, start_ms / 1000, duration, orig_volume)
        finally:
            audio.unlink(missing_ok=True)
        extra = self.cl.clip_music_extra_data(
            t, audio_asset_start_time=start_ms, overlap_duration=int(duration * 1000),
            original_volume=round(orig_volume, 2), music_volume=1.0,
        )
        return mixed, extra

    def _download(self, url: str, dest: Path):
        if not url or url == "None":
            raise RuntimeError("Şarkının indirme adresi yok")
        r = requests.get(url, stream=True, timeout=60, proxies=self.cl.private.proxies or None)
        r.raise_for_status()
        with dest.open("wb") as f:
            for chunk in r.iter_content(1 << 16):
                f.write(chunk)

    # ---------- müzik ----------
    def trending_tracks(self) -> list[dict]:
        """Instagram'ın o an trend olan müzikleri (hesap Türkiye ayarlı olduğu için Türkiye trendleri)."""
        found: dict[str, dict] = {}
        for fn, args in ((self.cl.music_trending, ("story_camera_clips_v2",)),
                         (self.cl.music_top_trends, ("music_in_feed", 30)),
                         (self.cl.music_trending, ("feed_post",))):
            try:
                raw = self._call(fn, *args)
            except Exception as e:  # noqa: BLE001
                log.info("@%s trend müzik alınamadı (%s): %s", self.username, getattr(fn, "__name__", fn), e)
                continue
            for t in _find_tracks(raw):
                found.setdefault(str(t["audio_cluster_id"]), t)
        return list(found.values())

    def search_tracks(self, query: str) -> list[dict]:
        return [t.model_dump(mode="json") for t in self._call(self.cl.search_music, query)]

    def upload_story(self, path: Path, kind: str, thumb: Optional[Path] = None, link: str = "", link_y: float = 0.78,
                     link_box: tuple = (0.5, 0.06)):
        """Hikaye paylaşır. Bağlantı çıkartmasının görüntüsü görsele basılmış olur (uygulama da böyle yapar);
        burada sadece aynı yere tıklanabilir alan eklenir. link_y: dikey merkez, link_box: (genişlik, yükseklik) oranı."""
        links = [StoryLink(webUri=link, x=0.5, y=link_y, width=link_box[0], height=link_box[1])] if link else []
        if kind == "video":
            return self._call(self.cl.video_upload_to_story, Path(path),
                              thumbnail=Path(thumb) if thumb else None, links=links)
        return self._call(self.cl.photo_upload_to_story, Path(path), links=links)

    def story_has_link(self, story) -> bool:
        """Instagram bağlantı çıkartmasını hikayeye gerçekten koydu mu?"""
        if getattr(story, "links", None):
            return True
        try:
            info = self._call(self.cl.story_info, str(story.pk), False)
            return bool(getattr(info, "links", None))
        except Exception as e:  # noqa: BLE001
            log.warning("@%s hikaye bağlantısı kontrol edilemedi: %s", self.username, e)
            return True  # kontrol edemiyorsak yanlış alarm verme

    def delete_story(self, story_pk: str):
        return self._call(self.cl.story_delete, str(story_pk))

    def story_views(self, story_pk: str) -> dict:
        """Hikayeyi kaç kişi gördü, kaç kişi beğendi ve ilk görenler."""
        import json as _json
        from instagrapi import config as _config
        pk = self.cl.media_pk(story_pk)
        params = {"supported_capabilities_new": _json.dumps(_config.SUPPORTED_CAPABILITIES)}
        res = self._call(self.cl.private_request, f"media/{pk}/list_reel_media_viewer/", params=params)
        viewers = res.get("viewers") or []
        names = [v.get("user", v).get("username") for v in viewers if isinstance(v, dict)]
        likes = sum(1 for v in viewers if isinstance(v, dict) and v.get("has_liked"))
        total = res.get("total_viewer_count") or res.get("user_count") or len(names)
        return {"views": int(total), "likes": likes, "viewers": [n for n in names if n][:50]}

    # ---------- profil ----------
    def profile(self) -> dict:
        u = self._call(self.cl.user_info, self.cl.user_id)
        acc = self._call(self.cl.account_info)
        return {
            "full_name": acc.full_name,
            "biography": acc.biography or "",
            "external_url": acc.external_url or "",
            "pic": str(acc.profile_pic_url),
            "is_private": acc.is_private,
            "is_business": bool(u.is_business),
            "account_type": u.account_type,  # 1 kişisel, 2 işletme, 3 içerik üreticisi
            "followers": u.follower_count,
            "following": u.following_count,
            "posts": u.media_count,
        }

    def edit_profile(self, full_name=None, biography=None, external_url=None):
        data = {}
        if full_name is not None:
            data["full_name"] = full_name
        if external_url is not None:
            data["external_url"] = external_url
        if data:
            self._call(self.cl.account_edit, **data)
        if biography is not None:
            self._call(self.cl.account_set_biography, biography)

    def change_username(self, new: str):
        self._call(self.cl.account_edit, username=new)
        self.username = new
        self.cl.username = new

    def change_picture(self, path: Path):
        return self._call(self.cl.account_change_picture, Path(path))

    # Instagram kategori kimliği: "Dijital içerik üreticisi" (Digital creator)
    DIGITAL_CREATOR = "2347428775505624"

    def make_professional(self, kind: str):
        if kind == "business":
            return self._call(self.cl.account_convert_to_business)
        return self._call(self.cl.account_convert_to_creator, category_id=self.DIGITAL_CREATOR)

    def set_public(self):
        return self._call(self.cl.account_set_public)

    def set_private(self):
        return self._call(self.cl.account_set_private)

    # ---------- istatistik ----------
    def media_stats(self, media_pk: str) -> dict:
        m = self._call(self.cl.media_info, media_pk, use_cache=False)
        stats = {
            "views": int(m.play_count or m.view_count or 0),
            "likes": int(m.like_count or 0),
            "comments": int(m.comment_count or 0),
        }
        # Profesyonel hesapta kaydetme / paylaşım / erişim de gelir
        try:
            ins = self.cl.insights_media(media_pk)
            found = _find_counts(ins)
            for key in ("saves", "shares", "reach"):
                if key in found:
                    stats[key] = found[key]
            if found.get("plays"):
                stats["views"] = max(stats["views"], found["plays"])
        except Exception as e:  # noqa: BLE001
            log.debug("@%s insights alınamadı: %s", self.username, e)
        return stats


_KEYS = {
    "saves": ("save_count", "saves", "saved_count"),
    "shares": ("share_count", "shares", "shares_count"),
    "reach": ("reach_count", "reach", "accounts_reached"),
    "plays": ("play_count", "plays", "video_view_count", "ig_reels_aggregated_all_plays_count"),
}


def _find_counts(obj, out=None) -> dict:
    """Instagram'ın iç içe insights cevabında sayıları bulur (yapısı sık değişiyor)."""
    out = {} if out is None else out
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                for name, keys in _KEYS.items():
                    if k in keys and name not in out:
                        out[name] = int(v)
            else:
                _find_counts(v, out)
    elif isinstance(obj, list):
        for v in obj:
            _find_counts(v, out)
    return out


def _find_tracks(obj, out=None) -> list[dict]:
    """Trend cevabının içindeki şarkıları bulur (cevabın yapısı ürüne göre değişiyor)."""
    out = [] if out is None else out
    if isinstance(obj, dict):
        if obj.get("audio_cluster_id") and obj.get("dash_manifest") is not None and obj.get("title"):
            try:
                out.append(extract_track(dict(obj)).model_dump(mode="json"))
                return out
            except Exception:  # noqa: BLE001
                pass
        for v in obj.values():
            _find_tracks(v, out)
    elif isinstance(obj, list):
        for v in obj:
            _find_tracks(v, out)
    return out
