import re


def clean_username(raw: str) -> str | None:
    """'@ali', 'Ali', 'instagram.com/ali/' -> 'ali'. Geçersizse None."""
    raw = raw.strip()
    m = re.search(r"instagram\.com/([A-Za-z0-9._]+)", raw)
    if m:
        raw = m.group(1)
    raw = raw.lstrip("@").lower().strip("/")
    return raw if re.fullmatch(r"[a-z0-9._]{1,30}", raw) else None
