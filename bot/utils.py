import re


def clean_username(raw: str) -> str | None:
    """'@ali', 'Ali', 'instagram.com/ali/' -> 'ali'. Geçersizse None."""
    raw = raw.strip()
    m = re.search(r"instagram\.com/([A-Za-z0-9._]+)", raw)
    if m:
        raw = m.group(1)
    raw = raw.lstrip("@").lower().strip("/")
    return raw if re.fullmatch(r"[a-z0-9._]{1,30}", raw) else None


def clean_sessionid(raw: str) -> str:
    """Yapıştırılan Session ID'yi temizler. Kabul edilenler: sadece değer, 'sessionid=...',
    tüm çerez satırı ('...; sessionid=...; ...'), tırnaklı değer. Geçersizse ValueError."""
    s = (raw or "").strip().strip('"\'').strip()
    if not s:
        return ""
    m = re.search(r"sessionid\s*[=:]\s*\"?([^;\s\"]+)", s, re.I)
    if m:
        s = m.group(1)
    s = s.strip().strip('"\'').replace(" ", "")
    s = s.replace("%3a", "%3A")
    if ":" in s and "%3A" not in s:      # çözülmüş haliyle yapıştırılmış
        s = s.replace(":", "%3A")
    if not re.match(r"^\d+%3A", s) or len(s) < 30:
        raise ValueError("Session ID geçersiz görünüyor. Doğrusu rakamla başlar, içinde %3A geçer "
                         "(örn. 1234567890%3AAbCd...%3A12%3A...). Çerezlerdeki 'sessionid' değerini tam kopyala.")
    return s


def normalize_proxy(raw: str) -> str:
    """Yaygın proxy biçimlerini instagrapi'nin istediği URL'ye çevirir.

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
    from urllib.parse import urlsplit
    try:
        u = urlsplit(p)
        return f"{u.hostname}:{u.port}" if u.hostname else "?"
    except ValueError:
        return "?"
