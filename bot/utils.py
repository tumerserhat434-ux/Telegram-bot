import re
from datetime import datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Istanbul")


def local(ts: float) -> datetime:
    """epoch -> Türkiye saati"""
    return datetime.fromtimestamp(ts, TZ)


def clean_username(raw: str) -> str | None:
    """'@ali', 'Ali', 'x.com/ali', 'twitter.com/ali/status/1' -> 'ali'. Geçersizse None."""
    raw = (raw or "").strip()
    m = re.search(r"(?:x|twitter)\.com/([A-Za-z0-9_]+)", raw)
    if m:
        raw = m.group(1)
    raw = raw.lstrip("@").strip("/").lower()
    return raw if re.fullmatch(r"[a-z0-9_]{1,15}", raw) else None


def normalize_proxy(raw: str) -> str:
    """http://user:pass@ip:port, socks5://..., user:pass@ip:port, ip:port:user:pass, ip:port -> URL"""
    p = (raw or "").strip()
    if not p:
        return ""
    if "://" in p:
        return p
    if "@" in p:
        return "http://" + p
    parts = p.split(":")
    if len(parts) == 2:
        return f"http://{parts[0]}:{parts[1]}"
    if len(parts) == 4:
        ip, port, user, pw = parts
        return f"http://{user}:{pw}@{ip}:{port}"
    raise ValueError("Proxy biçimi anlaşılamadı. Örnek: ip:port:kullanici:sifre")


def mask_proxy(p: str) -> str:
    if not p:
        return ""
    from urllib.parse import urlsplit
    try:
        u = urlsplit(normalize_proxy(p))
        return f"{u.hostname}:{u.port}" if u.hostname else "?"
    except ValueError:
        return "?"


def render_reply(template: str, name: str, username: str) -> str:
    """Yanıt şablonundaki {ad} ve {kullanici} yerlerini doldurur."""
    first = (name or username or "").split()[0] if (name or username) else ""
    return (template.replace("{ad}", first).replace("{kullanici}", "@" + username if username else "")).strip()


def tweet_length(text: str) -> int:
    """X'in karakter sayımına yakın: bağlantı 23 sayılır, emoji ve Asya karakterleri 2."""
    t = re.sub(r"https?://\S+", "x" * 23, text)
    n = 0
    for ch in t:
        o = ord(ch)
        n += 2 if (o > 0x2FFF and not 0xFE00 <= o <= 0xFE0F and o != 0x200D) else 1
    return n
