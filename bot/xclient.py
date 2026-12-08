"""X (Twitter) hesabı: twikit ile giriş ve işlemler.

Giriş iki yolla olur:
  cookie    tarayıcıdan alınan auth_token + ct0 çerezleri (en güvenilir yol)
  password  kullanıcı adı / e-posta / şifre (+ isteğe bağlı 2FA anahtarı)
Başarılı girişten sonra çerezler data/x_cookies.json'a yazılır; yeniden başlatmada tekrar giriş yapılmaz.
"""
import asyncio
import json
import logging
import os
from pathlib import Path

from twikit import Client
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


class LoginError(Exception):
    pass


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
    if isinstance(e, TimeoutError):
        return s
    if isinstance(e, OSError) or "proxy" in s.lower() or "ConnectError" in type(e).__name__:
        return f"Bağlantı hatası (proxy kopuk olabilir): {type(e).__name__}"
    return f"{type(e).__name__}: {s[:200]}"


class XAccount:
    def __init__(self, db, vault, cookies_path: Path):
        self.db = db
        self.vault = vault
        self.cookies_path = cookies_path
        self.client: Client | None = None
        self.me: dict | None = None        # {"id", "username", "name", "followers"}
        self.lock = asyncio.Lock()

    # ---------- ayarlar ----------
    @property
    def configured(self) -> bool:
        m = self.db.get("x_method")
        if m == "cookie":
            return bool(self.db.get("x_auth_token"))
        if m == "password":
            return bool(self.db.get("x_user") and self.db.get("x_password"))
        return self.cookies_path.exists()

    @property
    def logged_in(self) -> bool:
        return self.me is not None

    def proxy(self) -> str:
        return self.db.get("proxy", "") or ""

    def save_cookie_login(self, auth_token: str, ct0: str):
        self.db.set("x_method", "cookie")
        self.db.set("x_auth_token", self.vault.enc(auth_token.strip()))
        self.db.set("x_ct0", self.vault.enc(ct0.strip()))
        self.forget_session()

    def save_password_login(self, user: str, email: str, password: str, totp: str):
        self.db.set("x_method", "password")
        self.db.set("x_user", user.strip().lstrip("@"))
        self.db.set("x_email", email.strip())
        self.db.set("x_password", self.vault.enc(password))
        self.db.set("x_totp", self.vault.enc(totp.replace(" ", "").strip()))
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
        self.forget_session()
        for k in ("x_method", "x_user", "x_email", "x_password", "x_totp", "x_auth_token", "x_ct0", "list_id"):
            self.db.delete(k)

    # ---------- giriş ----------
    def _new_client(self) -> Client:
        return Client(language="tr-TR", proxy=self.proxy() or None, timeout=40)

    def _save_cookies(self):
        self.cookies_path.parent.mkdir(parents=True, exist_ok=True)
        self.client.save_cookies(str(self.cookies_path))
        os.chmod(self.cookies_path, 0o600)

    async def _verify(self) -> dict:
        user = await asyncio.wait_for(self.client.user(), CALL_TIMEOUT)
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
            method = self.db.get("x_method")
            # 2) Çerezle giriş
            if method == "cookie":
                auth = self.vault.dec(self.db.get("x_auth_token", ""))
                ct0 = self.vault.dec(self.db.get("x_ct0", ""))
                if not auth:
                    raise LoginError("auth_token kayıtlı değil (ya da şifre anahtarı değişmiş). Panelden tekrar gir.")
                self.client.set_cookies({"auth_token": auth, **({"ct0": ct0} if ct0 else {})})
                try:
                    self.me = await self._verify()
                except Unauthorized as e:
                    raise LoginError("auth_token / ct0 geçersiz ya da süresi dolmuş. Tarayıcıdan yenisini al.") from e
            # 3) Şifreyle giriş
            elif method == "password":
                user = self.db.get("x_user", "")
                password = self.vault.dec(self.db.get("x_password", ""))
                if not user or not password:
                    raise LoginError("Kullanıcı adı/şifre kayıtlı değil. Panelden gir.")
                email = self.db.get("x_email", "") or None
                totp = self.vault.dec(self.db.get("x_totp", "")) or None
                try:
                    await asyncio.wait_for(self.client.login(
                        auth_info_1=user, auth_info_2=email, password=password, totp_secret=totp,
                    ), 180)
                except BadRequest as e:
                    raise LoginError(
                        "X şifreyle girişi reddetti. Sunucu IP'lerinden şifreli giriş sık engellenir: "
                        "en kolayı çerezle giriş (README'de anlatılıyor).\n" + str(e)[:200]) from e
                self.me = await self._verify()
            else:
                raise LoginError("X hesabı henüz eklenmedi. Panel → Hesap'tan ekle.")
            self._save_cookies()
            return self.me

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


__all__ = ["XAccount", "LoginError", "explain", "TwitterException", "TooManyRequests", "AccountLocked",
           "AccountSuspended", "Unauthorized", "Forbidden"]
