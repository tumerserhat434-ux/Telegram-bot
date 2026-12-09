"""X (Twitter) hesabı: twikit ile giriş ve işlemler.

Giriş iki yolla olur:
  password  kullanıcı adı / e-posta / şifre. X e-posta kodu ya da 2FA kodu isterse bot
            Telegram'dan sorar, kod /kod 123456 ile ya da panelden girilir.
            (2FA gizli anahtarı girilmişse 2FA kodu otomatik üretilir.)
  cookie    tarayıcıdan alınan auth_token + ct0 çerezleri
Başarılı girişten sonra çerezler data/x_cookies.json'a yazılır; yeniden başlatmada tekrar giriş yapılmaz.
"""
import asyncio
import json
import logging
import os
from pathlib import Path

import pyotp

from . import xfix  # twikit yaması: Client kullanılmadan önce yüklenmeli

from . import browser_login  # noqa: E402

_PATCHES = (xfix,)
from twikit import Client
from twikit.ui_metrics import solve_ui_metrics
from twikit.utils import Flow, find_dict
from twikit.errors import (
    AccountLocked,
    AccountSuspended,
    BadRequest,
    Forbidden,
    TooManyRequests,
    TwitterException,
    Unauthorized,
)

log = logging.getLogger(__name__)
CALL_TIMEOUT = 60
CODE_TIMEOUT = 15 * 60   # kod için en fazla bekleme (sn)


class CodeBox:
    """Girişte X'in istediği kodu Telegram/panelden bekler."""

    def __init__(self):
        self.prompt: str | None = None   # None değilse kod bekleniyor
        self.kind = ""
        self._code: str | None = None
        self._event = asyncio.Event()

    @property
    def waiting(self) -> bool:
        return self.prompt is not None

    def provide(self, code: str) -> bool:
        if not self.waiting:
            return False
        self._code = code.strip().replace(" ", "")
        self._event.set()
        return True

    def cancel(self):
        if self.waiting:
            self._code = None
            self._event.set()

    async def wait(self, kind: str, prompt: str) -> str:
        self.kind, self.prompt, self._code = kind, prompt, None
        self._event.clear()
        try:
            await asyncio.wait_for(self._event.wait(), CODE_TIMEOUT)
        except asyncio.TimeoutError:
            raise LoginError(f"Kod {CODE_TIMEOUT // 60} dk içinde girilmedi. Panelden ya da /giris ile tekrar dene.") from None
        finally:
            self.prompt = None
        if not self._code:
            raise LoginCancelled("Giriş iptal edildi.")
        return self._code


class LoginError(Exception):
    pass


class LoginCancelled(LoginError):
    """Kod beklenirken hesap bilgileri değişti / yeniden giriş istendi."""


def _secondary(resp) -> str:
    try:
        return find_dict(resp, "secondary_text", find_one=True)[0]["text"]
    except (IndexError, KeyError, TypeError):
        return ""


def _x_message(e: Exception) -> str:
    s = str(e)
    m = __import__("re").search(r'"message":"([^"]+)"', s)
    return (m.group(1) if m else s)[:200]


_SUBTASK_VERSIONS = {
    "action_list": 2, "alert_dialog": 1, "app_download_cta": 1, "check_logged_in_account": 1,
    "choice_selection": 3, "contacts_live_sync_permission_prompt": 0, "cta": 7, "email_verification": 2,
    "end_flow": 1, "enter_date": 1, "enter_email": 2, "enter_password": 5, "enter_phone": 2,
    "enter_recaptcha": 1, "enter_text": 5, "enter_username": 2, "generic_urt": 3, "in_app_notification": 1,
    "interest_picker": 3, "js_instrumentation": 1, "menu_dialog": 1, "notifications_permission_prompt": 2,
    "open_account": 2, "open_home_timeline": 1, "open_link": 1, "phone_verification": 4, "privacy_options": 1,
    "security_key": 3, "select_avatar": 4, "select_banner": 2, "settings_list": 7, "show_code": 1,
    "sign_up": 2, "sign_up_review": 4, "tweet_selection_urt": 1, "update_users": 1, "upload_media": 1,
    "user_recommendations_list": 4, "user_recommendations_urt": 1, "wait_spinner": 3, "web_modal": 1,
}


def explain(e: Exception) -> str:
    """X hatasını Türkçe, kısa ve ne yapılacağını söyleyen bir metne çevirir."""
    s = str(e)
    if isinstance(e, AccountSuspended):
        return "X hesabı askıya alınmış (suspended). x.com'dan hesaba girip itiraz etmen gerekiyor."
    if isinstance(e, AccountLocked):
        return ("X hesabı kilitlendi (doğrulama istiyor). Telefondan/tarayıcıdan x.com'a gir, çıkan "
                "doğrulamayı (bulmaca, e-posta/SMS kodu) tamamla, sonra panelden Giriş'e bas.")
    if isinstance(e, Unauthorized):
        return ("X oturumu geçersiz (çerez süresi dolmuş ya da çıkış yapılmış). Panel → Hesap'tan "
                "yeni auth_token/ct0 gir veya şifreyle tekrar giriş yap.")
    if isinstance(e, TooManyRequests):
        return "X istek sınırına takıldı (429). Bot otomatik mola verecek."
    if isinstance(e, Forbidden) and "226" in s:
        return "X bu işlemi otomatik/spam sandı (hata 226). Bir süre yanıt atılmayacak."
    if "<html" in s.lower() or "<!doctype" in s.lower():
        code = getattr(getattr(e, "response", None), "status_code", None) or (403 if isinstance(e, Forbidden) else "?")
        return (f"X isteği reddetti (HTTP {code}, HTML sayfa döndü). Genelde X'in istediği güvenlik kimliği "
                "(X-Client-Transaction-Id) kabul edilmediğinde ya da IP engellendiğinde olur. Botu güncelle "
                "(git pull + pip install), olmazsa /log çıktısını gönder.")
    if isinstance(e, TimeoutError) or type(e) is RuntimeError:
        return s
    if isinstance(e, OSError) or "proxy" in s.lower() or "ConnectError" in type(e).__name__:
        return f"Bağlantı hatası (proxy kopuk olabilir): {type(e).__name__}"
    return f"{type(e).__name__}: {s[:200]}"


class XAccount:
    """Tek bir X hesabı. Ayarları settings tablosunda `acc{id}.` önekiyle, proxy'si accounts tablosunda durur."""

    def __init__(self, acc_id: int, db, vault, cookies_path: Path, notify=None):
        self.id = acc_id
        self.notify = notify          # async def notify(text)
        self.codes = CodeBox()
        self.db = db
        self.vault = vault
        self.cookies_path = cookies_path
        self.client: Client | None = None
        self.me: dict | None = None        # {"id", "username", "name", "followers"}
        self.lock = asyncio.Lock()

    # ---------- ayarlar ----------
    def get(self, key, default=""):
        return self.db.get(f"acc{self.id}.{key}", default)

    def set(self, key, value):
        self.db.set(f"acc{self.id}.{key}", value)

    @property
    def configured(self) -> bool:
        m = self.get("x_method")
        if m == "cookie":
            return bool(self.get("x_auth_token"))
        if m == "password":
            return bool(self.get("x_user") and self.get("x_password"))
        return self.cookies_path.exists()

    @property
    def label(self) -> str:
        """Bildirimlerde görünen ad: bağlıysa @kullanıcı, değilse son bilinen ad."""
        if self.me:
            return "@" + self.me["username"]
        u = self.get("last_username") or self.get("x_user")
        return "@" + u if u else f"Hesap #{self.id}"

    @property
    def logged_in(self) -> bool:
        return self.me is not None

    def proxy(self) -> str:
        row = self.db.account(self.id)
        return (row["proxy"] if row else "") or ""

    def save_cookie_login(self, auth_token: str, ct0: str):
        self.codes.cancel()
        self.set("x_method", "cookie")
        self.set("x_auth_token", self.vault.enc(auth_token.strip()))
        self.set("x_ct0", self.vault.enc(ct0.strip()))
        self.forget_session()

    def save_password_login(self, user: str, email: str, password: str, totp: str):
        self.codes.cancel()
        self.set("x_method", "password")
        self.set("x_user", user.strip().lstrip("@"))
        self.set("x_email", email.strip())
        self.set("x_password", self.vault.enc(password))
        self.set("x_totp", self.vault.enc(totp.replace(" ", "").strip()))
        self.forget_session()

    def forget_session(self):
        """Kayıtlı çerezleri siler; bir sonraki girişte kayıtlı bilgilerle baştan girilir."""
        self.me = None
        self.client = None
        try:
            self.cookies_path.unlink()
        except FileNotFoundError:
            pass

    def logout(self):
        import shutil
        self.codes.cancel()
        self.forget_session()
        self.db.delete_prefix(f"acc{self.id}.")
        shutil.rmtree(self.cookies_path.parent.parent / "browser" / str(self.id), ignore_errors=True)

    # ---------- giriş ----------
    def _new_client(self) -> Client:
        return Client(language="tr-TR", proxy=self.proxy() or None, timeout=40)

    def _save_cookies(self):
        self.cookies_path.parent.mkdir(parents=True, exist_ok=True)
        self.client.save_cookies(str(self.cookies_path))
        os.chmod(self.cookies_path, 0o600)

    async def _verify(self) -> dict:
        user = await asyncio.wait_for(self.client.user(), CALL_TIMEOUT)
        self.set("last_username", user.screen_name)
        return {"id": str(user.id), "username": user.screen_name, "name": user.name,
                "followers": getattr(user, "followers_count", 0)}

    async def login(self) -> dict:
        """Giriş yapar; başarısızsa twikit hatasını ya da LoginError fırlatır."""
        async with self.lock:
            self.me = None
            self.client = self._new_client()
            # 1) Kayıtlı oturum
            if self.cookies_path.exists():
                try:
                    self.client.load_cookies(str(self.cookies_path))
                    self.me = await self._verify()
                    self._save_cookies()
                    return self.me
                except (Unauthorized, json.JSONDecodeError, KeyError) as e:
                    log.warning("Kayıtlı X oturumu geçersiz: %s", e)
                    self.cookies_path.unlink(missing_ok=True)
                    self.client = self._new_client()
            method = self.get("x_method")
            # 2) Çerezle giriş
            if method == "cookie":
                auth = self.vault.dec(self.get("x_auth_token"))
                ct0 = self.vault.dec(self.get("x_ct0"))
                if not auth:
                    raise LoginError("auth_token kayıtlı değil (ya da şifre anahtarı değişmiş). Panelden tekrar gir.")
                self.client.set_cookies({"auth_token": auth, **({"ct0": ct0} if ct0 else {})})
                try:
                    self.me = await self._verify()
                except Unauthorized as e:
                    raise LoginError("auth_token / ct0 geçersiz ya da süresi dolmuş. Tarayıcıdan yenisini al.") from e
            # 3) Şifreyle giriş
            elif method == "password":
                user = self.get("x_user")
                password = self.vault.dec(self.get("x_password"))
                if not user or not password:
                    raise LoginError("Kullanıcı adı/şifre kayıtlı değil. Panelden gir.")
                email = self.get("x_email") or None
                totp = self.vault.dec(self.get("x_totp")) or None
                try:
                    if browser_login.available():
                        try:
                            cookies = await browser_login.login(
                                user, email, password, totp, self.proxy() or None, self._ask_raw,
                                profile_dir=self.cookies_path.parent.parent / "browser" / str(self.id))
                        except browser_login.BrowserLoginError as e:
                            if "şifre yanlış" in str(e):
                                raise LoginError(str(e)) from e
                            err = RuntimeError(str(e))   # geçici: sonra yeniden denenir
                            err.retry_after = e.retry_after
                            raise err from e
                        self.client.set_cookies({k: v for k, v in cookies.items()
                                                 if k in ("auth_token", "ct0", "twid", "kdt", "att", "guest_id")})
                    else:
                        await self._password_flow(user, email, password, totp)
                except BadRequest as e:
                    raise LoginError(
                        "X şifreyle girişi reddetti (kullanıcı adı/şifre/kod hatalı olabilir ya da X bu IP'den "
                        "girişe izin vermiyor; proxy dene).\nX: " + _x_message(e)) from e
                self.me = await self._verify()
            else:
                raise LoginError("X hesabı henüz eklenmedi. Panel → Hesap'tan ekle.")
            self._save_cookies()
            return self.me

    async def _ask_raw(self, kind: str, text: str) -> str:
        return await self._ask(kind, text)

    async def _ask(self, kind: str, text: str) -> str:
        label = {"email": "📧 X e-posta/SMS doğrulama kodu istiyor",
                 "2fa": "🔐 X iki adımlı doğrulama (2FA) kodu istiyor",
                 "alt": "🪪 X ek bilgi istiyor"}[kind]
        how = ("Cevabı gönder: /kod CEVAP  (ya da panelden gir)" if kind == "alt"
               else "Kodu gönder: /kod 123456  (ya da panelden gir)")
        if self.notify:
            await self.notify(f"[{self.label}] {label}\n{text}\n\n{how}\n⏳ {CODE_TIMEOUT // 60} dk içinde girmen lazım.")
        return await self.codes.wait(kind, text)

    async def _password_flow(self, user: str, email: str | None, password: str, totp: str | None):
        """twikit'in giriş akışı; tek farkı kodları terminal yerine Telegram/panelden almak."""
        c = self.client
        c.http.cookies.clear()
        flow = Flow(c, await c._get_guest_token())
        await flow.execute_task(params={"flow_name": "login"}, data={
            "input_flow_data": {"flow_context": {"debug_overrides": {}, "start_location": {"location": "splash_screen"}}},
            "subtask_versions": _SUBTASK_VERSIONS,
        })
        await flow.sso_init("apple")
        await flow.execute_task({"subtask_id": "LoginJsInstrumentationSubtask",
                                 "js_instrumentation": {"response": solve_ui_metrics(await c._ui_metrics()),
                                                        "link": "next_link"}})
        await flow.execute_task({"subtask_id": "LoginEnterUserIdentifierSSO", "settings_list": {
            "setting_responses": [{"key": "user_identifier", "response_data": {"text_data": {"result": user}}}],
            "link": "next_link"}})
        password_sent = False
        for _ in range(12):
            task = flow.task_id
            log.info("X giriş adımı: %s", task)
            if task is None or task in ("LoginSuccessSubtask", "OpenAccount", "OpenHomeTimeline"):
                break
            if task == "DenyLoginSubtask":
                raise LoginError("X girişi reddetti: " + _secondary(flow.response))
            if task == "LoginEnterAlternateIdentifierSubtask":
                answer = email or await self._ask("alt", _secondary(flow.response) or
                                                  "Hesabın e-posta adresini ya da telefon numarasını yaz.")
                email = None   # aynı cevabı tekrar gönderme
                await flow.execute_task({"subtask_id": task, "enter_text": {"text": answer, "link": "next_link"}})
            elif task == "LoginEnterPassword":
                if password_sent:
                    raise LoginError("X şifreyi kabul etmedi.")
                password_sent = True
                await flow.execute_task({"subtask_id": task, "enter_password": {"password": password, "link": "next_link"}})
            elif task == "LoginAcid":
                code = await self._ask("email", _secondary(flow.response) or "E-postana gelen kodu gir.")
                await flow.execute_task({"subtask_id": task, "enter_text": {"text": code, "link": "next_link"}})
            elif task == "LoginTwoFactorAuthChallenge":
                code = pyotp.TOTP(totp).now() if totp else await self._ask(
                    "2fa", _secondary(flow.response) or "Authenticator uygulamasındaki 6 haneli kodu gir.")
                totp = None    # otomatik kod reddedilirse ikinci seferde sor
                await flow.execute_task({"subtask_id": task, "enter_text": {"text": code, "link": "next_link"}})
            elif task == "AccountDuplicationCheck":
                await flow.execute_task({"subtask_id": task, "check_logged_in_account": {"link": "AccountDuplicationCheck_false"}})
            elif task in ("ArkoseLogin", "LoginArkoseChallenge") or "Arkose" in task or "Captcha" in task:
                raise LoginError("X bulmaca (captcha) istiyor. Telefondan x.com'a bir kere bu hesapla gir, sonra tekrar dene; "
                                 "olmazsa çerezle giriş yap.")
            else:
                raise LoginError(f"X bilinmeyen bir adım istedi ({task}). Çerezle giriş yapmayı dene.")
        if not c.get_cookies().get("auth_token"):
            raise LoginError("Giriş tamamlanamadı (X oturum vermedi).")

    def cancel_code(self):
        self.codes.cancel()

    # ---------- işlemler ----------
    async def call(self, coro_fn, *args, timeout=CALL_TIMEOUT, **kwargs):
        if not self.client or not self.me:
            raise Unauthorized("Giriş yapılmamış")
        try:
            return await asyncio.wait_for(coro_fn(*args, **kwargs), timeout)
        except asyncio.TimeoutError:
            raise TimeoutError(f"X {timeout} sn içinde cevap vermedi (proxy yavaş/kopuk olabilir)") from None

    async def user_by_name(self, username: str):
        return await self.call(self.client.get_user_by_screen_name, username)

    async def user_tweets(self, user_id: str, count=20):
        return list(await self.call(self.client.get_user_tweets, user_id, "Tweets", count=count))

    async def list_tweets(self, list_id: str, count=40, cursor=None):
        return await self.call(self.client.get_list_tweets, list_id, count=count, cursor=cursor)

    async def create_private_list(self, name: str) -> str:
        lst = await self.call(self.client.create_list, name, "", is_private=True)
        return str(lst.id)

    async def add_list_member(self, list_id: str, user_id: str):
        await self.call(self.client.add_list_member, list_id, user_id)

    async def remove_list_member(self, list_id: str, user_id: str):
        await self.call(self.client.remove_list_member, list_id, user_id)

    async def reply(self, tweet_id: str, text: str) -> str:
        t = await self.call(self.client.create_tweet, text=text, reply_to=tweet_id)
        return str(getattr(t, "id", "") or "")

    async def like(self, tweet_id: str):
        await self.call(self.client.favorite_tweet, tweet_id)


    # ---------- profil ----------
    def _form_headers(self) -> dict:
        h = dict(self.client._base_headers)
        h.pop("content-type", None)
        return h

    async def _api_post(self, path: str, data: dict):
        resp, _ = await self.call(self.client.post, f"https://x.com/i/api/1.1/{path}", data=data,
                                  headers=self._form_headers())
        return resp

    async def profile(self) -> dict:
        u = await self.call(self.client.get_user_by_id, self.me["id"])
        url = ""
        if u.urls:
            url = u.urls[0].get("expanded_url") or u.url or ""
        img = (u.profile_image_url or "").replace("_normal.", "_400x400.")
        self.me.update(username=u.screen_name, name=u.name, followers=u.followers_count)
        return {"username": u.screen_name, "name": u.name, "bio": u.description or "", "url": url,
                "location": u.location or "", "image": img, "banner": u.profile_banner_url or "",
                "followers": u.followers_count, "following": u.following_count, "tweets": u.statuses_count}

    async def update_profile(self, name: str, bio: str, url: str, location: str):
        await self._api_post("account/update_profile.json",
                             {"name": name, "description": bio, "url": url, "location": location})
        self.me["name"] = name

    async def upload_image(self, data: bytes, category: str | None = None) -> str:
        return str(await self.call(self.client.upload_media, data, wait_for_completion=True,
                                   media_category=category, timeout=180))

    async def update_avatar(self, data: bytes):
        mid = await self.upload_image(data)
        await self._api_post("account/update_profile_image.json",
                             {"media_id": mid, "skip_status": "1", "return_user": "true"})

    async def update_banner(self, data: bytes):
        mid = await self.upload_image(data)
        await self._api_post("account/update_profile_banner.json", {"media_id": mid, "skip_status": "1"})

    async def username_available(self, username: str) -> tuple[bool, str]:
        resp, _ = await self.call(self.client.get, "https://x.com/i/api/i/users/username_available.json",
                                  params={"username": username, "full_name": "", "email": ""},
                                  headers=self.client._base_headers)
        if isinstance(resp, dict):
            return bool(resp.get("valid")), resp.get("desc") or resp.get("msg") or resp.get("reason") or ""
        return True, ""

    async def change_username(self, new: str):
        ok, why = await self.username_available(new)
        if not ok:
            raise ValueError(f"@{new} alınamıyor: {why or 'kullanımda ya da geçersiz'}")
        await self._api_post("account/settings.json", {"screen_name": new})
        self.me["username"] = new
        if self.get("x_method") == "password":
            self.set("x_user", new)

    # ---------- tweet ----------
    async def post_tweet(self, text: str, images: list[bytes] | None = None) -> str:
        media_ids = [await self.upload_image(b, "tweet_image") for b in (images or [])]
        t = await self.call(self.client.create_tweet, text=text, media_ids=media_ids or None, timeout=90)
        return str(getattr(t, "id", "") or "")

    async def tweet_metrics(self, tweet_id: str) -> dict:
        t = await self.call(self.client.get_tweet_by_id, tweet_id)
        return {"views": int(t.view_count or 0), "likes": t.favorite_count or 0, "replies": t.reply_count or 0,
                "retweets": t.retweet_count or 0, "quotes": t.quote_count or 0, "bookmarks": t.bookmark_count or 0}


__all__ = ["XAccount", "LoginError", "explain", "TwitterException", "TooManyRequests", "AccountLocked",
           "AccountSuspended", "Unauthorized", "Forbidden"]
