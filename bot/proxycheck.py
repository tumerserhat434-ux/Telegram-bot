"""Proxy testi: çalışıyor mu, hangi IP/ülke (Türkiye mi), ne kadar hızlı, Instagram'a erişiyor mu."""
import time

import requests

TIMEOUT = 12
UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")


def _flag(cc: str) -> str:
    cc = (cc or "").upper()
    return "".join(chr(0x1F1E6 + ord(c) - 65) for c in cc) if len(cc) == 2 and cc.isalpha() else ""


def _explain(e: Exception) -> str:
    s = str(e)
    if "407" in s:
        return "Proxy kullanıcı adı veya şifresi hatalı (407)"
    if isinstance(e, (requests.exceptions.ConnectTimeout, requests.exceptions.ReadTimeout)):
        return "Proxy yanıt vermiyor (zaman aşımı)"
    if isinstance(e, requests.exceptions.SSLError):
        return "SSL hatası (proxy HTTPS trafiğini bozuyor olabilir)"
    if isinstance(e, requests.exceptions.ProxyError) or "Proxy" in s:
        return "Proxy'ye bağlanılamadı (IP, port veya biçim yanlış olabilir)"
    if isinstance(e, requests.exceptions.ConnectionError):
        return "Bağlantı kurulamadı"
    return f"{type(e).__name__}: {s[:120]}"


def test_proxy(proxy: str) -> dict:
    """Senkron çalışır; asyncio.to_thread ile çağır."""
    s = requests.Session()
    s.headers["User-Agent"] = UA
    if proxy:
        s.proxies = {"http": proxy, "https": proxy}
    result = {"ok": False, "proxy": bool(proxy)}

    t0 = time.monotonic()
    try:
        r = s.get("https://ipinfo.io/json", timeout=TIMEOUT)
        r.raise_for_status()
        info = r.json()
    except Exception as e:  # noqa: BLE001
        try:  # ipinfo kapalıysa en azından IP'yi öğren
            r = s.get("https://api.ipify.org?format=json", timeout=TIMEOUT)
            r.raise_for_status()
            info = {"ip": r.json().get("ip")}
        except Exception:  # noqa: BLE001
            result["error"] = _explain(e)
            return result
    result.update(
        ok=True,
        latency_ms=int((time.monotonic() - t0) * 1000),
        ip=info.get("ip"),
        country=info.get("country", ""),
        flag=_flag(info.get("country", "")),
        city=info.get("city", ""),
        org=info.get("org", ""),
        turkey=(info.get("country", "") or "").upper() == "TR",
    )

    # IP sabit mi? (her istekte değişen "rotating" proxy Instagram oturumlarını düşürür)
    try:
        r = s.get("https://api.ipify.org?format=json", timeout=TIMEOUT)
        ip2 = r.json().get("ip")
        if ip2 and result["ip"] and ip2 != result["ip"]:
            result["rotating"] = True
            result["ip2"] = ip2
    except Exception:  # noqa: BLE001
        pass

    try:
        r = s.get("https://www.instagram.com/", timeout=TIMEOUT, allow_redirects=True)
        if r.status_code == 429:
            result["instagram"] = "limited"
        elif r.status_code < 500:
            result["instagram"] = "ok"
        else:
            result["instagram"] = f"HTTP {r.status_code}"
    except Exception as e:  # noqa: BLE001
        result["instagram"] = "fail"
        result["instagram_error"] = _explain(e)
    return result
