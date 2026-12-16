"""Instagram tarafı (instagrapi). Bu sınıftaki tüm metodlar senkron çalışır;
motor bunları asyncio.to_thread ile çağırır."""
import random
import time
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

# Profilin postlarını okumanın yolları. Instagram biri için "something went wrong" derse sıradaki denenir;
# çalışan yol hesap başına hatırlanır.
POST_MODES = ("ranked", "plain", "username", "web")
POST_MODE_NAMES = {"ranked": "uygulama akışı (sıralı)", "plain": "uygulama akışı (sade)",
                   "username": "kullanıcı adıyla akış", "web": "web (GraphQL)"}


def _hard_error(e: Exception) -> bool:
    """Başka yol denemenin anlamı olmayan hatalar: hız sınırı, kısıtlama, giriş."""
    s = f"{type(e).__name__} {e}".lower()
    return (isinstance(e, (PleaseWaitFewMinutes, LoginRequired, ChallengeRequired)) or "429" in s
            or "wait a few minutes" in s or "feedback_required" in s or "feedbackrequired" in s)


def _response_detail(cl) -> str:
    """Son isteğin HTTP durumu ve cevabın başı (teşhis için)."""
    r = getattr(cl, "last_response", None)
    if r is None:
        return ""
    try:
        body = " ".join((r.text or "").split())[:200]
    except Exception:  # noqa: BLE001
        body = ""
    return f"HTTP {getattr(r, 'status_code', '?')} {body}"


def _media_to_raw(m) -> dict:
    """instagrapi Media nesnesini raw_media biçimine çevirir (web yolu için)."""
    taken = getattr(m, "taken_at", None)
    user = getattr(m, "user", None)
    return {
        "pk": str(m.pk), "id": str(getattr(m, "id", "") or f"{m.pk}_{getattr(user, 'pk', '')}"),
        "code": getattr(m, "code", "") or "", "media_type": int(getattr(m, "media_type", 0) or 0),
        "product_type": getattr(m, "product_type", "") or "",
        "taken_at": int(taken.timestamp()) if taken else 0,
        "user_pk": str(getattr(user, "pk", "") or ""), "username": getattr(user, "username", "") or "",
        "is_ad": False,
    }

PHOTO, VIDEO, ALBUM = 1, 2, 8

# Her hesap Instagram'a farklı bir gerçek Android telefon gibi görünsün diye cihaz havuzu.
# Sadece donanım alanları; uygulama sürümü kütüphanenin güncel değeri kalır.
DEVICE_POOL = [
    {"android_version": 34, "android_release": "14", "dpi": "480dpi", "resolution": "1080x2340",
     "manufacturer": "samsung", "device": "dm1q", "model": "SM-S911B", "cpu": "qcom"},          # Galaxy S23
    {"android_version": 34, "android_release": "14", "dpi": "450dpi", "resolution": "1080x2340",
     "manufacturer": "samsung", "device": "a54x", "model": "SM-A546B", "cpu": "s5e8835"},       # Galaxy A54
    {"android_version": 33, "android_release": "13", "dpi": "600dpi", "resolution": "1440x3088",
     "manufacturer": "samsung", "device": "b0q", "model": "SM-S908B", "cpu": "qcom"},          # Galaxy S22 Ultra
    {"android_version": 34, "android_release": "14", "dpi": "450dpi", "resolution": "1080x2340",
     "manufacturer": "samsung", "device": "a34x", "model": "SM-A346B", "cpu": "mt6877"},       # Galaxy A34
    {"android_version": 33, "android_release": "13", "dpi": "300dpi", "resolution": "720x1600",
     "manufacturer": "samsung", "device": "a14", "model": "SM-A145F", "cpu": "mt6769"},        # Galaxy A14
    {"android_version": 33, "android_release": "13", "dpi": "440dpi", "resolution": "1080x2400",
     "manufacturer": "Xiaomi/Redmi", "device": "tapas", "model": "23021RAA2Y", "cpu": "qcom"}, # Redmi Note 12
    {"android_version": 34, "android_release": "14", "dpi": "440dpi", "resolution": "1080x2400",
     "manufacturer": "Xiaomi", "device": "fuxi", "model": "2211133G", "cpu": "qcom"},          # Xiaomi 13
    {"android_version": 33, "android_release": "13", "dpi": "440dpi", "resolution": "1080x2400",
     "manufacturer": "Xiaomi/POCO", "device": "redwood", "model": "22101320G", "cpu": "qcom"},  # Poco X5 Pro
    {"android_version": 34, "android_release": "14", "dpi": "560dpi", "resolution": "1440x3216",
     "manufacturer": "OnePlus", "device": "salami", "model": "CPH2449", "cpu": "qcom"},        # OnePlus 11
    {"android_version": 34, "android_release": "14", "dpi": "420dpi", "resolution": "1080x2400",
     "manufacturer": "Google/google", "device": "panther", "model": "Pixel 7", "cpu": "panther"},
    {"android_version": 33, "android_release": "13", "dpi": "480dpi", "resolution": "1080x2400",
     "manufacturer": "OPPO", "device": "OP4F2F", "model": "CPH2359", "cpu": "mt6893"},         # Oppo Reno8
    {"android_version": 33, "android_release": "13", "dpi": "480dpi", "resolution": "1080x2412",
     "manufacturer": "realme", "device": "RE5C3B", "model": "RMX3771", "cpu": "mt6877"},       # realme 11 Pro
]
DEVICE_NAMES = {"SM-S911B": "Galaxy S23", "SM-A546B": "Galaxy A54", "SM-S908B": "Galaxy S22 Ultra",
                "SM-A346B": "Galaxy A34", "SM-A145F": "Galaxy A14", "23021RAA2Y": "Redmi Note 12",
                "2211133G": "Xiaomi 13", "22101320G": "Poco X5 Pro", "CPH2449": "OnePlus 11",
                "CPH2359": "Oppo Reno8", "RMX3771": "realme 11 Pro"}


def pick_device(username: str, avoid_models: set[str] | None = None) -> dict:
    """Kullanıcı adına göre telefon seçer; diğer hesapların kullandığı modelleri atlar."""
    import hashlib
    h = int(hashlib.sha256(username.encode()).hexdigest(), 16)
    avoid = avoid_models or set()
    for i in range(len(DEVICE_POOL)):
        d = DEVICE_POOL[(h + i) % len(DEVICE_POOL)]
        if d["model"] not in avoid:
            return dict(d)
    return dict(DEVICE_POOL[h % len(DEVICE_POOL)])   # havuz doluysa tekrar kullan


def used_models(sessions_dir: Path, except_user: str = "") -> set[str]:
    """Kayıtlı oturum dosyalarındaki telefon modelleri."""
    import json
    out = set()
    for f in sessions_dir.glob("*.json"):
        if f.stem == except_user:
            continue
        try:
            out.add(json.loads(f.read_text()).get("device_settings", {}).get("model", ""))
        except (OSError, ValueError):
            pass
    return out


def _find_request_count(obj, depth=0):
    """Instagram cevabında 'request' geçen sayısal bir alan arar (bildirim kutusu sayacı)."""
    if depth > 6:
        return None
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, int) and not isinstance(v, bool) and "request" in str(k).lower() and v >= 0:
                return v
        for v in obj.values():
            r = _find_request_count(v, depth + 1)
            if r is not None:
                return r
    elif isinstance(obj, list):
        for v in obj[:50]:
            r = _find_request_count(v, depth + 1)
            if r is not None:
                return r
    return None


def _first_int(obj: dict, keys) -> Optional[int]:
    for k in keys:
        v = obj.get(k) if isinstance(obj, dict) else None
        if isinstance(v, int) and not isinstance(v, bool):
            return v
    return None


def _find_link_clicks(obj, depth=0) -> Optional[int]:
    """Cevapta bağlantı tıklaması sayısını arar (alan adı 'link' ve 'tap'/'click' içerir)."""
    if depth > 7:
        return None
    if isinstance(obj, dict):
        for k, v in obj.items():
            kl = str(k).lower()
            if ("link" in kl and ("tap" in kl or "click" in kl)) and isinstance(v, int) and not isinstance(v, bool):
                return v
            if kl in ("link_clicks", "website_clicks", "sticker_taps") and isinstance(v, dict):
                n = _first_int(v, ("value", "count", "total"))
                if n is not None:
                    return n
        for v in obj.values():
            r = _find_link_clicks(v, depth + 1)
            if r is not None:
                return r
    elif isinstance(obj, list):
        for v in obj[:50]:
            r = _find_link_clicks(v, depth + 1)
            if r is not None:
                return r
    return None


def _link_fields(obj, path="", depth=0, out=None) -> list[str]:
    """Teşhis için: cevapta adı link/tap/click/sticker geçen alanlar (yol=değer)."""
    out = [] if out is None else out
    if depth > 7 or len(out) >= 25:
        return out
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{path}.{k}" if path else str(k)
            kl = str(k).lower()
            if any(w in kl for w in ("link", "tap", "click", "sticker")):
                out.append(f"{p}={str(v)[:40]}" if not isinstance(v, (dict, list)) else f"{p}=<{type(v).__name__}>")
            _link_fields(v, p, depth + 1, out)
    elif isinstance(obj, list):
        for i, v in enumerate(obj[:10]):
            _link_fields(v, f"{path}[{i}]", depth + 1, out)
    return out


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


def is_reel(m: dict) -> bool:
    """Reels videosu."""
    return m["product_type"] == "clips"


REQ_TIMEOUT = (15, 40)   # (bağlanma, okuma) sn: takılan proxy bağlantısı hesabı sonsuza kadar kilitlemesin


_FLAKY = ("bad_record_mac", "bad record mac", "decryption failed", "unexpected_eof", "eof occurred",
          "connection reset", "connection aborted", "remotedisconnected")


def _flaky(e: Exception) -> bool:
    t = (str(e) + " " + repr(getattr(e, "__cause__", ""))).lower()
    return any(k in t for k in _FLAKY) and "private transport" not in t


def _reset_pools(sess):
    from requests.adapters import HTTPAdapter
    for ad in list(sess.adapters.values()):
        if isinstance(ad, HTTPAdapter) and type(ad) is HTTPAdapter:
            try:
                ad.close()          # bağlantı havuzunu boşaltır, adaptör kullanılmaya devam eder
            except Exception:  # noqa: BLE001
                pass


def _plain_transport(cl):
    try:
        cl._configure_private_session_retry("requests")
    except Exception as e:  # noqa: BLE001
        log.warning("klasik bağlantıya geçilemedi: %s", e)


def _add_timeouts(cl):
    """instagrapi bazı isteklerde zaman aşımı vermiyor: cevap gelmeyen bağlantı sonsuza kadar bekliyordu."""
    for name in ("private", "public", "graphql"):
        sess = getattr(cl, name, None)
        if sess is None or getattr(sess, "_pb_timeout", False):
            continue
        orig = sess.request

        def request(method, url, *a, _orig=orig, _name=name, **kw):
            if kw.get("timeout") is None:
                kw["timeout"] = REQ_TIMEOUT
            if _name != "private":
                return _orig(method, url, *a, **kw)
            if getattr(cl, "_pb_plain", False) and getattr(cl, "private_transport", "") != "requests":
                _plain_transport(cl)          # kayıtlı ayar yüklenince curl'e dönmüş olabilir
            try:
                return _orig(method, url, *a, **kw)
            except Exception as e:  # noqa: BLE001
                if str(method).upper() == "GET" and _flaky(e):
                    # mobil proxy IP değiştirirken açık bağlantı bozuluyor (bad record mac / EOF):
                    # eski bağlantıları kapatıp okuma isteğini bir kez daha dene (POST tekrarlanmaz)
                    log.info("bağlantı bozuldu (%s), yeni bağlantıyla tekrar deneniyor", str(e)[:80])
                    _reset_pools(sess)
                    time.sleep(2)
                    return _orig(method, url, *a, **kw)
                # instagrapi'nin yeni HTTP/2 (curl) bağlantısı bazı proxy'lerde kopuyor:
                # bu hesap için klasik bağlantıya geçip isteği bir kez daha dene
                if "private transport" not in str(e) or getattr(cl, "_pb_plain", False):
                    raise
                log.warning("HTTP/2 bağlantısı proxy'de koptu (%s), klasik bağlantıya geçiliyor", e)
                cl._pb_plain = True
                _plain_transport(cl)
                return _orig(method, url, *a, **kw)

        sess.request = request
        sess._pb_timeout = True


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
        self._link_logged: set = set()   # bağlantı tıklaması bulunamayan hikayeler (bir kez günlüğe yazılır)
        self.cl = Client()
        self.cl.delay_range = [0.2, 0.6]  # her istek arasına küçük, insan benzeri gecikme
        _add_timeouts(self.cl)
        if proxy:
            self.cl.set_proxy(proxy)
        phone_dev = session_file.with_suffix(".phonedev")
        if not session_file.exists() and phone_dev.exists():
            # Oturum telefon modundan aktarıldı: API aynı telefon ve aynı Instagram sürümü gibi görünsün
            try:
                import json
                self.cl.set_device(json.loads(phone_dev.read_text()))
                self.cl.set_user_agent()
            except (OSError, ValueError) as e:
                log.warning("@%s telefon cihaz bilgisi okunamadı: %s", username, e)
                self.cl.set_device(pick_device(username, used_models(session_file.parent, username)))
        elif not session_file.exists():
            # Yeni giriş: her hesaba farklı telefon. Kayıtlı oturumu olan hesabın cihazı
            # değiştirilmez (Instagram'a "yeni cihazdan giriş" gibi görünmesin).
            self.cl.set_device(pick_device(username, used_models(session_file.parent, username)))
            self._use_newest_app()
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
            from .utils import clean_sessionid
            try:
                sid = clean_sessionid(self.sessionid)
            except ValueError as e:
                sid = ""
                self.notify(f"⚠️ @{self.username}: {e} Şifreyle girilmeye çalışılacak.")
            if sid:
                try:
                    self.cl.login_by_sessionid(sid)
                    self.cl.account_info()   # Session ID gerçekten çalışıyor mu?
                    self._after_login()
                    return True
                except Exception as e:  # noqa: BLE001
                    if isinstance(e, PleaseWaitFewMinutes) or "429" in str(e) or isinstance(e, OSError):
                        raise  # geçici hata: sonra tekrar dene
                    # Session ID'nin süresi dolmuş / çıkış yapılmış: şifreyle girmeyi dene
                    log.warning("@%s Session ID ile girilemedi: %s", self.username, e)
                    self.notify(f"⚠️ @{self.username}: Session ID artık geçerli değil (süresi dolmuş ya da "
                                "hesaptan çıkış yapılmış). Şifreyle girilmeye çalışılıyor. Olmazsa telefondan "
                                "yeni Session ID alıp panele gir.")
                    self.cl.set_settings({})
                    self.sessionid = ""

        try:
            try:
                self.cl.login(self.username, self.password)
            except Exception as e:  # noqa: BLE001
                if "ClientNeedsUpgrade" not in type(e).__name__ and "out of date" not in str(e):
                    raise
                # Instagram bu uygulama sürümünü kabul etmiyor: kütüphanenin bildiği en yeni sürümle bir kez daha dene
                if not self._use_newest_app():
                    raise
                log.info("@%s eski uygulama sürümü reddedildi, %s ile tekrar deneniyor",
                         self.username, self.cl.device_settings.get("app_version"))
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

    def _use_newest_app(self) -> bool:
        """Cihaz aynı kalır, Instagram uygulama sürümü kütüphanenin bildiği en yenisine çekilir."""
        try:
            from instagrapi import config as igc
            apps = getattr(igc, "APP_SETTINGS", {}) or {}
            def ver(v):
                try:
                    return tuple(int(x) for x in str(v).split("."))
                except ValueError:
                    return ()
            newest = max(apps.values(), key=lambda a: ver(a.get("app_version")), default=None)
            if not newest or newest.get("app_version") == self.cl.device_settings.get("app_version"):
                return False
            dev = {**self.cl.device_settings, **{k: v for k, v in newest.items() if v}}
            self.cl.set_device(dev)
            self.cl.set_user_agent()
            return True
        except Exception as e:  # noqa: BLE001
            log.info("Uygulama sürümü güncellenemedi: %s", e)
            return False

    def _after_login(self):
        self.session_file.parent.mkdir(parents=True, exist_ok=True)
        self.cl.dump_settings(self.session_file)
        self.logged_in = True

    def _call(self, fn, *args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (LoginRequired, ChallengeRequired):
            # Burada tekrar giriş yapılmaz: işlem kilidi tutulurken uzun süren giriş tüm hesabı kilitliyordu.
            # Giriş döngüsü birkaç saniye içinde devralır (bekleme, bildirim, kod isteği orada).
            log.info("@%s oturumu düştü, giriş döngüsü tekrar bağlanacak", self.username)
            self.logged_in = False
            raise

    # ---------- işlemler ----------
    def following_count(self, user_pk: str = "") -> Optional[int]:
        """Profilde görünen takip sayısı."""
        try:
            info = self._call(self.cl.user_info_v1, str(user_pk or self.cl.user_id))
            return int(info.following_count)
        except Exception as e:  # noqa: BLE001
            log.info("@%s takip sayısı okunamadı: %s", self.username, e)
            return None

    def _following_pages(self, user_pk: str, order: str = "", max_pages: int = 40) -> dict[str, tuple]:
        """Takip listesini sayfa sayfa çeker. Instagram devam kodu vermezse
        kaldığı yerden (sayı ile) devam etmeyi dener."""
        found: dict[str, tuple] = {}
        max_id = ""
        for _ in range(max_pages):
            params = {"count": 200, "rank_token": self.cl.rank_token,
                      "search_surface": "follow_list_page", "query": "", "enable_groups": "true"}
            if order:
                params["order"] = order
            if max_id:
                params["max_id"] = max_id
            res = self.cl.private_request(f"friendships/{user_pk}/following/", params=params)
            before = len(found)
            for u in res.get("users", []) or []:
                pk = str(u.get("pk") or u.get("pk_id") or "")
                if pk:
                    priv = u.get("is_private")
                    found[pk] = ((u.get("username") or "").lower(), None if priv is None else bool(priv))
            if len(found) == before:
                break
            nxt = res.get("next_max_id")
            if nxt:
                max_id = str(nxt)
            elif res.get("big_list"):
                max_id = str(len(found))
            else:
                break
            time.sleep(random.uniform(1, 2.5))
        return found

    def following_of_full(self, user_pk: str) -> list[tuple[str, str, Optional[bool]]]:
        """Takip listesi; profildeki sayıdan eksik gelirse farklı sıralamalarla
        tekrar çekip birleştirir (Instagram listeyi bazen yarım gönderiyor)."""
        expected = self.following_count(user_pk)
        found: dict[str, tuple] = {}
        for order in ("", "date_followed_earliest", "date_followed_latest"):
            try:
                found.update(self._call(self._following_pages, user_pk, order))
            except Exception as e:  # noqa: BLE001
                if not found:
                    raise
                log.info("@%s takip listesi (%s) alınamadı: %s", self.username, order or "varsayılan", e)
            log.info("@%s takip listesi: %d / profilde %s (%s)", self.username, len(found),
                     expected, order or "varsayılan")
            if not expected or len(found) >= expected * 0.98:
                break
            time.sleep(random.uniform(2, 4))
        return [(pk, un, priv) for pk, (un, priv) in found.items()]

    def following(self) -> list[tuple[str, str, Optional[bool]]]:
        """Bu hesabın takip ettiği kişiler: [(pk, username)]"""
        return self.following_of_full(str(self.cl.user_id))

    def following_of(self, user_pk: str) -> list[tuple[str, str, Optional[bool]]]:
        return self.following_of_full(str(user_pk))

    def profile(self, username: str) -> dict:
        """Kullanıcı adından pk, gizlilik ve takip sayısı."""
        u = self._call(self.cl.user_info_by_username_v1, username)
        return {"pk": str(u.pk), "is_private": bool(u.is_private), "following": int(u.following_count or 0)}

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

    def set_public(self):
        return self._call(self.cl.account_set_public)

    DIGITAL_CREATOR = "2347428775505624"   # "Dijital içerik üreticisi" kategorisi

    def make_creator(self):
        """Hesabı profesyonel hesaba (içerik üreticisi, kategori: dijital içerik üreticisi) çevirir."""
        def run():
            data = {
                "entry_point": "setting", "creator_destination_migration": "false",
                "to_account_type": "3", "category_id": self.DIGITAL_CREATOR,
                "should_show_category": "1", "should_show_public_contacts": "0",
            }
            return self.cl.private_request("business/account/convert_account/", data=self.cl.with_default_data(data))
        return self._call(run)

    def upload_post(self, path: str, caption: str = "") -> tuple[str, str]:
        """Fotoğraf gönderisi paylaşır. Dönüş: (gönderi kodu, medya kimliği)."""
        m = self._call(self.cl.photo_upload, Path(path), caption)
        return getattr(m, "code", "") or "", str(getattr(m, "pk", "") or "")

    def upload_story(self, path: str, link: str = "", link_box: Optional[dict] = None) -> str:
        """Hikaye paylaşır. Bağlantının görünen çıkartması resme çizilir; Instagram'a da
        aynı yere tıklanabilir bağlantı alanı gönderilir. Dönüş: hikaye kimliği."""
        from instagrapi.types import StoryLink
        links = []
        if link:
            box = link_box or {"x": 0.5, "y": 0.84, "width": 0.6, "height": 0.055}
            links = [StoryLink(webUri=link, **box)]
        m = self._call(self.cl.photo_upload_to_story, Path(path), "", links=links)
        return str(getattr(m, "pk", "") or "")

    def story_stats(self, story_pk: str) -> dict:
        """Hikaye istatistikleri: izlenme, izleyenlerden birkaçı ve (profesyonel hesapta) bağlantı tıklaması."""
        out: dict = {"views": None, "link_clicks": None, "viewers": []}
        res = self._call(self.cl.private_request, f"media/{story_pk}/list_reel_media_viewer/",
                         params={"supported_capabilities_new": "[]"})
        out["views"] = _first_int(res, ("total_viewer_count", "user_count", "viewer_count"))
        out["viewers"] = [(v.get("user") or v).get("username", "") for v in (res.get("viewers") or [])[:30]]
        out["viewers"] = [u for u in out["viewers"] if u]
        out["link_clicks"] = _find_link_clicks(res)
        seen = {"viewers": _link_fields(res)}
        if out["views"] is None or out["link_clicks"] is None:
            try:
                info = self._call(self.cl.private_request, f"media/{story_pk}/info/")
                item = (info.get("items") or [{}])[0]
                seen["info"] = _link_fields(item)
                if out["views"] is None:
                    out["views"] = _first_int(item, ("total_viewer_count", "viewer_count"))
                if out["link_clicks"] is None:
                    out["link_clicks"] = _find_link_clicks(item)
            except Exception as e:  # noqa: BLE001
                log.info("@%s hikaye bilgisi okunamadı: %s", self.username, e)
        if out["link_clicks"] is None:
            try:   # sadece profesyonel (işletme/içerik üretici) hesaplarda çalışır
                ins = self._call(self.cl.insights_media, story_pk)
                out["link_clicks"] = _find_link_clicks(ins)
                seen["insights"] = _link_fields(ins)
            except Exception as e:  # noqa: BLE001
                seen["insights"] = [f"hata: {str(e)[:80]}"]
        # Sayı bulunamazsa 0 yazma ("—" gösterilir); ne geldiği günlüğe yazılsın ki düzeltilebilsin
        if out["link_clicks"] is None and story_pk not in self._link_logged:
            self._link_logged.add(story_pk)
            log.info("@%s hikaye %s bağlantı tıklaması bulunamadı. Gelen alanlar: %s", self.username, story_pk, seen)
        return out

    def post_stats(self, media_pk: str) -> dict:
        info = self._call(self.cl.private_request, f"media/{media_pk}/info/")
        item = (info.get("items") or [{}])[0]
        return {"likes": _first_int(item, ("like_count",)), "comments": _first_int(item, ("comment_count",)),
                "views": _first_int(item, ("view_count", "play_count", "ig_play_count"))}

    def add_to_highlight(self, story_pk: str, title: str) -> str:
        """Hikayeyi bu adlı öne çıkana ekler; yoksa yeni öne çıkan oluşturur. 'added' | 'created' döner."""
        media_id = f"{story_pk}_{self.cl.user_id}"
        want = title.strip().casefold()
        for h in self._call(self.cl.user_highlights_v1, str(self.cl.user_id)):
            if (h.title or "").strip().casefold() == want:
                self._call(self.cl.highlight_add_stories, str(h.pk).replace("highlight:", ""), [media_id])
                return "added"
        self._call(self.cl.highlight_create, title.strip(), [media_id])
        return "created"

    def delete_story(self, story_pk: str) -> bool:
        return bool(self._call(self.cl.story_delete, str(story_pk)))

    def delete_post(self, media_pk: str) -> bool:
        return bool(self._call(self.cl.media_delete, str(media_pk)))

    def find_story_near(self, ts: int) -> str:
        """Kimliği kaydedilmemiş eski paylaşımlar için: verilen zamana en yakın kendi hikayesi."""
        stories = self._call(self.cl.user_stories, str(self.cl.user_id))
        best, gap = "", 10 ** 9
        for st in stories:
            t = int(st.taken_at.timestamp()) if getattr(st, "taken_at", None) else 0
            if abs(t - ts) < gap:
                best, gap = str(st.pk), abs(t - ts)
        return best if gap <= 900 else ""

    def post_pk_from_code(self, code: str) -> str:
        return str(self._call(self.cl.media_pk_from_code, code))

    def pending_requests(self, max_pages: int = 40) -> tuple[int, bool]:
        """Hesaba gelen, onay bekleyen takip isteği sayısı. (sayı, daha_fazlası_var_mı)

        Instagram tek seferde en fazla ~200 istek döner. Devamı için next_max_id
        gelmezse son kişinin kimliğiyle bir sonraki sayfa istenir; yeni kişi gelmezse durulur.
        """
        def as_int(v):
            if isinstance(v, bool):
                return None
            if isinstance(v, int):
                return v
            if isinstance(v, str) and v.strip().isdigit():
                return int(v.strip())
            if isinstance(v, dict):  # {"count": N} gibi
                for k in ("count", "total", "total_count", "num"):
                    n = as_int(v.get(k))
                    if n is not None:
                        return n
            return None

        def fetch():
            seen: set[str] = set()
            max_id, truncated, total = None, False, None
            for _ in range(max_pages):
                params = {"max_id": max_id} if max_id else {}
                res = self.cl.private_request("friendships/pending/", params=params)
                users = res.get("users", []) or []
                pks = [str(u.get("pk") or u.get("pk_id") or u.get("id") or "") for u in users]
                new = [pk for pk in pks if pk and pk not in seen]
                page_size = as_int(res.get("page_size")) or 200
                if max_id is None:
                    total = as_int(res.get("friend_requests"))
                    log.info("@%s takip istekleri: ilk sayfa %d kişi, friend_requests=%r, "
                             "truncate_at=%r, page_size=%r, big_list=%s, next_max_id=%s",
                             self.username, len(users), str(res.get("friend_requests"))[:80],
                             res.get("truncate_follow_requests_at_index"), res.get("page_size"),
                             res.get("big_list"), bool(res.get("next_max_id")))
                if not new:
                    return len(seen), truncated, total
                seen.update(new)
                # Sayfa tam doluysa (200) Instagram devamını haber vermese de liste kesilmiş olabilir
                truncated = (bool(res.get("big_list")) or bool(res.get("next_max_id"))
                             or len(users) >= page_size)
                if not truncated:
                    return len(seen), False, total
                max_id = res.get("next_max_id") or new[-1]
            return len(seen), True, total

        count, more, total = self._call(fetch)
        if total is not None and total >= count:
            return total, False
        if more:
            # Liste 200'de kesildiyse bildirim kutusundaki sayacı dene
            try:
                inbox = self._call(self.cl.news_inbox_v1)
                n = _find_request_count(inbox)
                log.info("@%s bildirim kutusu istek sayacı: %s", self.username, n)
                if n and n >= count:
                    return n, False
            except Exception as e:  # noqa: BLE001
                log.info("@%s bildirim kutusu okunamadı: %s", self.username, e)
        return count, more

    def device_name(self) -> str:
        d = self.cl.device_settings or {}
        model = d.get("model", "")
        return DEVICE_NAMES.get(model, model)

    def posts_by(self, mode: str, user_pk: str, username: str = "", amount: int = 12) -> list[dict]:
        """Kişinin en yeni medyaları, belirtilen yolla (tek istek)."""
        if mode == "web":
            return [_media_to_raw(m) for m in self.cl.user_medias_gql(int(user_pk), amount)]
        if mode == "ranked":
            res = self.cl.private_request(f"feed/user/{user_pk}/", params={
                "count": amount, "rank_token": self.cl.rank_token, "ranked_content": "true"})
        elif mode == "plain":
            res = self.cl.private_request(f"feed/user/{user_pk}/", params={"count": amount})
        elif mode == "username":
            if not username:
                raise ValueError("kullanıcı adı bilinmiyor")
            res = self.cl.private_request(f"feed/user/{username}/username/", params={"count": amount})
        else:
            raise ValueError(f"bilinmeyen yol: {mode}")
        return [m for m in (raw_media(i) for i in res.get("items", []) or []) if m]

    def user_posts(self, user_pk: str, username: str = "", amount: int = 12) -> list[dict]:
        """Kişinin profilindeki en yeni medyalar. Hatırlanan yol hata verirse diğer yollar denenir."""
        mode = getattr(self, "_posts_mode", "ranked")
        modes = [mode] + [m for m in POST_MODES if m != mode]
        last_err: Exception | None = None
        for m in modes:
            try:
                out = self._call(self.posts_by, m, user_pk, username, amount)
            except Exception as e:  # noqa: BLE001
                if _hard_error(e):
                    raise
                last_err = e
                seen = getattr(self, "_posts_fail_logged", set())
                if m not in seen:   # her yolun ilk hatası ayrıntısıyla günlüğe
                    self._posts_fail_logged = seen | {m}
                    log.warning("@%s profil okuma yolu '%s' hata verdi: %s | %s",
                                self.username, m, e, _response_detail(self.cl))
                continue
            if m != mode:
                log.info("@%s profil okuma yolu değişti: %s → %s", self.username, mode, m)
                self._posts_mode = m
            return out
        raise last_err if last_err else RuntimeError("profil okunamadı")

    def profile_test(self, username: str) -> list[str]:
        """/profiltest için: kişiyi bulur ve postları her yolla okumayı dener."""
        lines = []
        try:
            info = self._call(self.cl.user_info_by_username_v1, username)
            pk = str(info.pk)
            lines.append(f"✅ Profil bilgisi: @{info.username} · {info.media_count} gönderi · "
                         f"{'gizli' if info.is_private else 'herkese açık'}")
        except Exception as e:  # noqa: BLE001
            return [f"❌ Profil bilgisi alınamadı: {str(e)[:150]}", f"   {_response_detail(self.cl)}"]
        now = time.time()
        for m in POST_MODES:
            try:
                items = self._call(self.posts_by, m, pk, username, 12)
                newest = max((x["taken_at"] for x in items), default=0)
                age = f", en yenisi {int((now - newest) // 60)} dk önce" if newest else ""
                lines.append(f"✅ {POST_MODE_NAMES[m]}: {len(items)} medya{age}")
            except Exception as e:  # noqa: BLE001
                lines.append(f"❌ {POST_MODE_NAMES[m]}: {str(e)[:120]}")
                d = _response_detail(self.cl)
                if d:
                    lines.append(f"   {d[:160]}")
            time.sleep(random.uniform(1.5, 3))
        lines.append(f"Şu an kullanılan yol: {POST_MODE_NAMES[getattr(self, '_posts_mode', 'ranked')]}")
        return lines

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
