"""X (Twitter) hesabı: resmi X API ile.

Uygulama anahtarları (API Key + API Key Secret) bir kere panelden/Telegram'dan girilir (geliştirici hesabı).
Her X hesabı uygulamaya bir kere PIN ile izin verir; bot sadece X'in verdiği erişim anahtarını (şifreli) saklar.
Şifre, çerez, tarayıcı yok.
"""
import asyncio
import logging

from .xapi import (
    AccountLocked,
    AccountSuspended,
    BadRequest,
    DuplicateTweet,
    Forbidden,
    NotFound,
    PaymentRequired,
    TooManyRequests,
    TwitterException,
    Unauthorized,
    UserNotFound,
    UserUnavailable,
    XApi,
    sniff_mime,
)

log = logging.getLogger(__name__)
CALL_TIMEOUT = 60


class LoginError(Exception):
    pass


class LoginCancelled(LoginError):
    pass


class NoCodes:
    """Eski kod bekleme kutusunun yerine: API ile giriş kod istemez."""
    waiting = False
    kind = ""
    prompt = None

    def provide(self, code):
        return False

    def cancel(self):
        pass


def explain(e: Exception) -> str:
    """X hatasını Türkçe, kısa ve ne yapılacağını söyleyen bir metne çevirir."""
    s = str(e)
    if isinstance(e, LoginError):
        return s
    if isinstance(e, PaymentRequired):
        return ("X API kredin bitti ya da hesapta ödeme yöntemi yok (402). developer.x.com → Billing'den kredi yükle; "
                "bot kendiliğinden devam eder.")
    if isinstance(e, AccountSuspended):
        return "X hesabı askıya alınmış (suspended)."
    if isinstance(e, AccountLocked):
        return "X hesabı kilitli. x.com'dan hesaba girip çıkan doğrulamayı tamamla."
    if isinstance(e, Unauthorized):
        return ("X izni geçersiz (401): uygulamanın izni kaldırılmış ya da API anahtarları değişmiş. "
                "Panelden hesabı yeniden bağla.")
    if isinstance(e, TooManyRequests):
        return "X API istek sınırına takıldı (429). Bot otomatik mola verecek."
    if isinstance(e, DuplicateTweet):
        return "Aynı tweet daha önce atılmış (X tekrar eden tweete izin vermiyor)."
    if isinstance(e, Forbidden):
        low = s.lower()
        if "oauth1-permissions" in low or "read-only" in low or "not configured with the appropriate" in low:
            return ("Uygulamanın izni sadece okuma. developer.x.com → uygulama → User authentication settings → "
                    "'Read and write' seç, sonra hesabı panelden yeniden bağla.")
        return f"X bu işleme izin vermedi (403): {s[:200]}"
    if isinstance(e, NotFound):
        return "Bulunamadı (silinmiş ya da gizli)."
    if isinstance(e, BadRequest):
        return f"X isteği kabul etmedi (400): {s[:200]}"
    if isinstance(e, TimeoutError):
        return s or "X zamanında cevap vermedi."
    if isinstance(e, TwitterException):
        return f"X hatası: {s[:200]}"
    if isinstance(e, OSError) or "ConnectError" in type(e).__name__ or "proxy" in s.lower():
        return f"Bağlantı hatası: {type(e).__name__}"
    return f"{type(e).__name__}: {s[:200]}"


class XAccount:
    """Tek bir X hesabı. Ayarları settings tablosunda `acc{id}.` önekiyle durur."""

    def __init__(self, acc_id: int, db, vault, app_keys, notify=None):
        self.id = acc_id
        self.db = db
        self.vault = vault
        self.app_keys = app_keys      # () -> (api_key, api_secret) ya da ("", "")
        self.notify = notify
        self.codes = NoCodes()
        self.client: XApi | None = None
        self.me: dict | None = None   # {"id", "username", "name", "followers"}
        self.lock = asyncio.Lock()

    # ---------- ayarlar ----------
    def get(self, key, default=""):
        return self.db.get(f"acc{self.id}.{key}", default)

    def set(self, key, value):
        self.db.set(f"acc{self.id}.{key}", value)

    @property
    def configured(self) -> bool:
        return bool(self.get("api_token") and self.get("api_secret"))

    @property
    def label(self) -> str:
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

    def save_tokens(self, token: str, secret: str, user_id: str = "", username: str = ""):
        self.set("api_token", self.vault.enc(token))
        self.set("api_secret", self.vault.enc(secret))
        if user_id:
            self.set("x_user_id", user_id)
        if username:
            self.set("last_username", username)
        self.forget_session()

    def forget_session(self):
        self.me = None
        old, self.client = self.client, None
        if old is not None:
            try:
                asyncio.get_running_loop().create_task(old.close())
            except RuntimeError:
                pass

    def logout(self):
        self.forget_session()
        self.db.delete_prefix(f"acc{self.id}.")

    # ---------- giriş ----------
    def _new_client(self) -> XApi:
        ck, cs = self.app_keys()
        if not (ck and cs):
            raise LoginError("X API anahtarları girilmedi. Panel → Ayarlar → X API anahtarları.")
        token, secret = self.vault.dec(self.get("api_token")), self.vault.dec(self.get("api_secret"))
        if not (token and secret):
            raise LoginError("Hesap X'e bağlanmamış (ya da şifreleme anahtarı değişmiş). Panelden yeniden bağla.")
        return XApi(ck, cs, token, secret, self.proxy() or None)

    async def login(self) -> dict:
        async with self.lock:
            self.forget_session()
            client = self._new_client()
            try:
                u = await asyncio.wait_for(client.me(), CALL_TIMEOUT)
            except Unauthorized as e:
                await client.close()
                raise LoginError(explain(e)) from e
            except BaseException:
                await client.close()
                raise
            self.client = client
            self.set("last_username", u.screen_name)
            self.set("x_user_id", u.id)
            self.me = {"id": u.id, "username": u.screen_name, "name": u.name, "followers": u.followers_count}
            return self.me

    def cancel_code(self):
        pass

    # ---------- işlemler ----------
    async def call(self, coro_fn, *args, timeout=CALL_TIMEOUT, **kwargs):
        if not self.client or not self.me:
            raise Unauthorized("Hesap bağlı değil")
        try:
            return await asyncio.wait_for(coro_fn(*args, **kwargs), timeout)
        except asyncio.TimeoutError:
            raise TimeoutError(f"X {timeout} sn içinde cevap vermedi") from None

    async def user_by_name(self, username: str):
        return await self.call(self.client.user_by_name, username)

    async def user_tweets(self, user_id: str, since_id: str | None = None, exclude_replies: bool = False):
        return await self.call(self.client.user_tweets, user_id, since_id, 5, exclude_replies)

    async def reply(self, tweet_id: str, text: str) -> str:
        return await self.call(self.client.create_tweet, text, None, tweet_id)

    # ---------- profil ----------
    async def profile(self) -> dict:
        u = await self.call(self.client.me)
        img = (u.profile_image_url or "").replace("_normal.", "_400x400.")
        self.me.update(username=u.screen_name, name=u.name, followers=u.followers_count)
        return {"username": u.screen_name, "name": u.name, "bio": u.description, "url": u.expanded_url,
                "location": u.location, "image": img, "banner": u.profile_banner_url,
                "followers": u.followers_count, "following": u.following_count, "tweets": u.statuses_count}

    async def update_profile(self, name: str, bio: str, url: str, location: str):
        await self.call(self.client.update_profile, name=name, description=bio, url=url, location=location)
        self.me["name"] = name

    async def update_avatar(self, data: bytes):
        await self.call(self.client.update_profile_image, data, timeout=120)

    async def update_banner(self, data: bytes):
        await self.call(self.client.update_profile_banner, data, timeout=120)

    async def change_username(self, new: str):
        raise ValueError("X API kullanıcı adı değiştirmeye izin vermiyor. Kullanıcı adını x.com'dan değiştir.")

    # ---------- tweet ----------
    async def upload_image(self, data: bytes) -> str:
        mime = sniff_mime(data)
        return await self.call(self.client.upload_media, data, mime,
                               "tweet_gif" if mime == "image/gif" else "tweet_image", timeout=180)

    async def post_tweet(self, text: str, images: list[bytes] | None = None) -> str:
        media_ids = [await self.upload_image(b) for b in (images or [])]
        return await self.call(self.client.create_tweet, text, media_ids or None, None, timeout=90)

    async def tweet_metrics(self, tweet_id: str) -> dict:
        d = await self.call(self.client.tweet, tweet_id)
        m = d.get("public_metrics") or {}
        return {"views": int(m.get("impression_count") or 0), "likes": m.get("like_count") or 0,
                "replies": m.get("reply_count") or 0, "retweets": m.get("retweet_count") or 0,
                "quotes": m.get("quote_count") or 0, "bookmarks": m.get("bookmark_count") or 0}


__all__ = ["XAccount", "LoginError", "LoginCancelled", "explain", "TwitterException", "TooManyRequests",
           "AccountLocked", "AccountSuspended", "Unauthorized", "Forbidden", "NotFound", "DuplicateTweet",
           "UserNotFound", "UserUnavailable", "PaymentRequired"]
