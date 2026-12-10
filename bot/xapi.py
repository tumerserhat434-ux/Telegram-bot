"""Resmi X API istemcisi (OAuth 1.0a kullanıcı bağlamı).

Uygulama anahtarları (API Key + Secret) geliştirici hesabından gelir; her X hesabı uygulamaya bir kere
PIN ile izin verir (oauth/request_token -> authorize -> oauth/access_token). Sonra bütün istekler o hesabın
erişim anahtarıyla imzalanır.
"""
import base64
import hashlib
import hmac
import secrets
import time
from datetime import datetime, timezone
from urllib.parse import parse_qsl, quote, urlsplit, urlunsplit

import httpx

API = "https://api.x.com"
TIMEOUT = 60


# ---------------------------------------------------------------- hatalar
class TwitterException(Exception):
    def __init__(self, msg: str = "", status: int | None = None, response=None):
        super().__init__(msg)
        self.status = status
        self.response = response


class BadRequest(TwitterException):
    pass


class Unauthorized(TwitterException):
    pass


class PaymentRequired(TwitterException):
    pass


class Forbidden(TwitterException):
    pass


class NotFound(TwitterException):
    pass


class TooManyRequests(TwitterException):
    def __init__(self, msg="", status=429, response=None, rate_limit_reset: int | None = None):
        super().__init__(msg, status, response)
        self.rate_limit_reset = rate_limit_reset


class DuplicateTweet(Forbidden):
    pass


class UserNotFound(NotFound):
    pass


class UserUnavailable(Forbidden):
    pass


class AccountSuspended(Forbidden):
    pass


class AccountLocked(Forbidden):
    pass


# ---------------------------------------------------------------- OAuth 1.0a
def _pct(s) -> str:
    return quote(str(s), safe="~-._")


def oauth_header(method: str, url: str, params: dict, consumer_key: str, consumer_secret: str,
                 token: str = "", token_secret: str = "", extra: dict | None = None,
                 nonce: str | None = None, timestamp: str | None = None) -> str:
    """RFC 5849 HMAC-SHA1 imzalı Authorization başlığı. `params`: sorgu + form gövdesi parametreleri."""
    parts = urlsplit(url)
    base_url = urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path, "", ""))
    oauth = {
        "oauth_consumer_key": consumer_key,
        "oauth_nonce": nonce or secrets.token_hex(16),
        "oauth_signature_method": "HMAC-SHA1",
        "oauth_timestamp": timestamp or str(int(time.time())),
        "oauth_version": "1.0",
    }
    if token:
        oauth["oauth_token"] = token
    oauth.update(extra or {})
    pairs = [(_pct(k), _pct(v)) for k, v in list(parse_qsl(parts.query, keep_blank_values=True))
             + list((params or {}).items()) + list(oauth.items())]
    param_str = "&".join(f"{k}={v}" for k, v in sorted(pairs))
    base = "&".join([method.upper(), _pct(base_url), _pct(param_str)])
    key = f"{_pct(consumer_secret)}&{_pct(token_secret or '')}"
    oauth["oauth_signature"] = base64.b64encode(hmac.new(key.encode(), base.encode(), hashlib.sha1).digest()).decode()
    return "OAuth " + ", ".join(f'{_pct(k)}="{_pct(v)}"' for k, v in sorted(oauth.items()))


# ---------------------------------------------------------------- veri nesneleri
def parse_time(s: str) -> datetime:
    s = (s or "").replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        return datetime.strptime(s, "%a %b %d %H:%M:%S %z %Y")


class User:
    def __init__(self, d: dict):
        pm = d.get("public_metrics") or {}
        self.id = str(d.get("id", ""))
        self.name = d.get("name", "")
        self.screen_name = d.get("username", "")
        self.description = d.get("description", "") or ""
        self.location = d.get("location", "") or ""
        self.url = d.get("url", "") or ""
        urls = ((d.get("entities") or {}).get("url") or {}).get("urls") or []
        self.expanded_url = (urls[0].get("expanded_url") if urls else "") or self.url
        self.profile_image_url = d.get("profile_image_url", "") or ""
        self.profile_banner_url = d.get("profile_banner_url", "") or ""
        self.followers_count = int(pm.get("followers_count") or 0)
        self.following_count = int(pm.get("following_count") or 0)
        self.statuses_count = int(pm.get("tweet_count") or 0)


class Tweet:
    def __init__(self, d: dict):
        refs = {r.get("type"): r.get("id") for r in d.get("referenced_tweets") or []}
        self.id = str(d.get("id", ""))
        note = (d.get("note_tweet") or {}).get("text")
        self.text = self.full_text = note or d.get("text", "") or ""
        self.created_at = d.get("created_at", "")
        self.in_reply_to = refs.get("replied_to")
        self.retweeted_tweet = refs.get("retweeted")
        self.is_quote_status = "quoted" in refs
        self.author_id = str(d.get("author_id", "") or "")
        self.public_metrics = d.get("public_metrics") or {}

    @property
    def created_at_datetime(self) -> datetime:
        return parse_time(self.created_at)


USER_FIELDS = "description,location,url,entities,profile_image_url,profile_banner_url,public_metrics"
TWEET_FIELDS = "created_at,referenced_tweets,author_id,note_tweet"


def _errors_text(j) -> str:
    if not isinstance(j, dict):
        return str(j)[:300]
    msgs = [j.get("detail") or j.get("title") or ""]
    for e in j.get("errors") or []:
        if isinstance(e, dict):
            msgs.append(e.get("detail") or e.get("message") or e.get("title") or "")
    return " | ".join(m for m in msgs if m)[:300] or str(j)[:300]


# ---------------------------------------------------------------- istemci
class XApi:
    def __init__(self, consumer_key: str, consumer_secret: str, token: str = "", token_secret: str = "",
                 proxy: str | None = None):
        self.ck, self.cs = consumer_key, consumer_secret
        self.token, self.token_secret = token, token_secret
        self.proxy = proxy or None
        self._http: httpx.AsyncClient | None = None

    def http(self) -> httpx.AsyncClient:
        if self._http is None or self._http.is_closed:
            self._http = httpx.AsyncClient(proxy=self.proxy, timeout=TIMEOUT)
        return self._http

    async def close(self):
        if self._http is not None:
            await self._http.aclose()
            self._http = None

    async def raw(self, method: str, url: str, *, params: dict | None = None, data: dict | None = None,
                  json: dict | None = None, files: dict | None = None, oauth_extra: dict | None = None,
                  token: str | None = None, token_secret: str | None = None) -> httpx.Response:
        params = {k: v for k, v in (params or {}).items() if v is not None}
        full = url if not params else url + ("&" if "?" in url else "?") + "&".join(
            f"{_pct(k)}={_pct(v)}" for k, v in params.items())
        body = data if (data and not files) else {}   # form gövdesi imzaya girer; JSON ve multipart girmez
        auth = oauth_header(method, full, body,
                            self.ck, self.cs, self.token if token is None else token,
                            self.token_secret if token_secret is None else token_secret, oauth_extra)
        r = await self.http().request(method, full, headers={"Authorization": auth}, data=data, json=json, files=files)
        return r

    async def request(self, method: str, path: str, **kw):
        url = path if path.startswith("http") else API + path
        r = await self.raw(method, url, **kw)
        return self._check(r)

    @staticmethod
    def _check(r: httpx.Response):
        try:
            j = r.json()
        except ValueError:
            j = None
        if r.status_code < 300:
            return j if j is not None else r.text
        msg = _errors_text(j) if j is not None else r.text[:300]
        low = msg.lower()
        if r.status_code == 429:
            reset = r.headers.get("x-rate-limit-reset")
            raise TooManyRequests(msg, response=r, rate_limit_reset=int(reset) if reset and reset.isdigit() else None)
        if r.status_code == 401:
            raise Unauthorized(msg, 401, r)
        if r.status_code == 402:
            raise PaymentRequired(msg, 402, r)
        if r.status_code == 403:
            if "duplicate" in low:
                raise DuplicateTweet(msg, 403, r)
            if "suspend" in low:
                raise AccountSuspended(msg, 403, r)
            if "locked" in low:
                raise AccountLocked(msg, 403, r)
            raise Forbidden(msg, 403, r)
        if r.status_code == 404:
            raise NotFound(msg, 404, r)
        if r.status_code == 400:
            raise BadRequest(msg, 400, r)
        raise TwitterException(f"HTTP {r.status_code}: {msg}", r.status_code, r)

    # ----- PIN ile bağlanma -----
    async def request_token(self) -> tuple[str, str, str]:
        """(oauth_token, oauth_token_secret, izin bağlantısı)"""
        r = await self.raw("POST", API + "/oauth/request_token", oauth_extra={"oauth_callback": "oob"},
                           token="", token_secret="")
        if r.status_code >= 300:
            self._check(r)
        q = dict(parse_qsl(r.text))
        if "oauth_token" not in q:
            raise TwitterException("X izin anahtarı vermedi: " + r.text[:200])
        return q["oauth_token"], q["oauth_token_secret"], f"{API}/oauth/authorize?oauth_token={q['oauth_token']}"

    async def access_token(self, req_token: str, req_secret: str, pin: str) -> dict:
        r = await self.raw("POST", API + "/oauth/access_token", oauth_extra={"oauth_verifier": pin.strip()},
                           token=req_token, token_secret=req_secret)
        if r.status_code >= 300:
            if r.status_code == 401:
                raise Unauthorized("PIN hatalı ya da süresi dolmuş. Yeni bağlantı al.", 401, r)
            self._check(r)
        q = dict(parse_qsl(r.text))
        if "oauth_token" not in q:
            raise TwitterException("X erişim anahtarı vermedi: " + r.text[:200])
        return q   # oauth_token, oauth_token_secret, user_id, screen_name

    # ----- kullanıcılar -----
    @staticmethod
    def _user(j) -> User:
        if not isinstance(j, dict) or not j.get("data"):
            text = _errors_text(j)
            if "suspend" in text.lower():
                raise UserUnavailable(text)
            raise UserNotFound(text or "Kullanıcı bulunamadı")
        return User(j["data"])

    async def me(self) -> User:
        return self._user(await self.request("GET", "/2/users/me", params={"user.fields": USER_FIELDS}))

    async def user_by_name(self, username: str) -> User:
        return self._user(await self.request("GET", f"/2/users/by/username/{quote(username)}",
                                             params={"user.fields": USER_FIELDS}))

    async def user_by_id(self, uid: str) -> User:
        return self._user(await self.request("GET", f"/2/users/{uid}", params={"user.fields": USER_FIELDS}))

    async def user_tweets(self, uid: str, since_id: str | None = None, max_results: int = 5,
                          exclude_replies: bool = False) -> tuple[list[Tweet], str | None]:
        """Kullanıcının son tweetleri (retweetler hariç). (tweetler, en yeni id)"""
        exclude = "retweets,replies" if exclude_replies else "retweets"
        j = await self.request("GET", f"/2/users/{uid}/tweets", params={
            "max_results": max(5, min(100, max_results)), "since_id": since_id, "exclude": exclude,
            "tweet.fields": TWEET_FIELDS})
        tweets = [Tweet(d) for d in (j or {}).get("data") or []]
        return tweets, ((j or {}).get("meta") or {}).get("newest_id")

    # ----- tweet -----
    async def create_tweet(self, text: str, media_ids: list[str] | None = None, reply_to: str | None = None) -> str:
        body: dict = {"text": text}
        if media_ids:
            body["media"] = {"media_ids": media_ids}
        if reply_to:
            body["reply"] = {"in_reply_to_tweet_id": reply_to}
        j = await self.request("POST", "/2/tweets", json=body)
        return str(((j or {}).get("data") or {}).get("id", ""))

    async def tweet(self, tid: str) -> dict:
        j = await self.request("GET", f"/2/tweets/{tid}", params={"tweet.fields": "public_metrics,created_at"})
        if not (j or {}).get("data"):
            raise NotFound(_errors_text(j))
        return j["data"]

    async def upload_media(self, data: bytes, mime: str, category: str = "tweet_image") -> str:
        files = {"media": ("image", data, mime)}
        j = await self.request("POST", "/2/media/upload", data={"media_category": category, "media_type": mime},
                               files=files)
        d = (j or {}).get("data") or j or {}
        mid = d.get("id") or d.get("media_id_string") or d.get("media_id")
        if not mid:
            raise TwitterException("X fotoğrafı kabul etmedi: " + str(j)[:200])
        return str(mid)

    # ----- profil (v1.1) -----
    async def update_profile(self, **fields):
        return await self.request("POST", "/1.1/account/update_profile.json",
                                  data={k: v for k, v in fields.items() if v is not None})

    async def update_profile_image(self, data: bytes):
        return await self.request("POST", "/1.1/account/update_profile_image.json",
                                  data={"image": base64.b64encode(data).decode(), "skip_status": "1"})

    async def update_profile_banner(self, data: bytes):
        return await self.request("POST", "/1.1/account/update_profile_banner.json",
                                  data={"banner": base64.b64encode(data).decode()})


def sniff_mime(data: bytes) -> str:
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return "image/jpeg"


def utcnow() -> datetime:
    return datetime.now(timezone.utc)
