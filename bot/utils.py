import re
import time
from datetime import datetime
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Istanbul")


def clean_username(raw: str) -> str | None:
    """'@ali', 'Ali', 'instagram.com/ali/' -> 'ali'. Geçersizse None."""
    raw = (raw or "").strip()
    m = re.search(r"instagram\.com/([A-Za-z0-9._]+)", raw)
    if m:
        raw = m.group(1)
    raw = raw.lstrip("@").lower().strip("/")
    return raw if re.fullmatch(r"[a-z0-9._]{1,30}", raw) else None


def normalize_proxy(raw: str) -> str:
    """Yaygın proxy biçimlerini URL'ye çevirir.

    http://user:pass@ip:port, socks5://..., user:pass@ip:port, ip:port:user:pass, ip:port
    """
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
    """Proxy'yi şifresiz gösterir: 1.2.3.4:8080"""
    if not p:
        return ""
    try:
        u = urlsplit(p)
        return f"{u.hostname}:{u.port}" if u.hostname else "?"
    except ValueError:
        return "?"


def now() -> float:
    return time.time()


def local(ts: float) -> datetime:
    return datetime.fromtimestamp(ts, TZ)


def fmt_time(ts: float | None) -> str:
    """Telegram mesajları için: 'Bugün 20:47', 'Yarın 13:12', 'Çar 21:40'."""
    if not ts:
        return "-"
    d = local(ts)
    today = local(time.time()).date()
    diff = (d.date() - today).days
    days = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
    prefix = {0: "Bugün", 1: "Yarın", -1: "Dün"}.get(diff, f"{d.day:02d}.{d.month:02d} {days[d.weekday()]}")
    return f"{prefix} {d:%H:%M}"
