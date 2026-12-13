"""Proxy testi: çalışıyor mu, hangi IP/ülke, ne kadar hızlı, Instagram'a erişiyor mu."""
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
    )

    # Bot asıl i.instagram.com'a bağlanıyor; ikisini de dene, biri geçerse yeter
    errs = []
    for url in ("https://www.instagram.com/", "https://i.instagram.com/api/v1/si/fetch_headers/"):
        for _ in range(2):              # mobil proxy ilk denemede kopabiliyor
            try:
                r = s.get(url, timeout=TIMEOUT, allow_redirects=True)
                if r.status_code == 429:
                    result["instagram"] = "limited"
                elif r.status_code < 500:
                    result["instagram"] = "ok"
                else:
                    result["instagram"] = f"HTTP {r.status_code}"
                result.pop("instagram_error", None)
                return result
            except Exception as e:  # noqa: BLE001
                errs.append(e)
                time.sleep(1)
    e = errs[-1]
    result["instagram"] = "fail"
    detail = str(e)
    for key in ("UNEXPECTED_EOF", "EOF occurred", "Connection reset", "WRONG_VERSION", "CERTIFICATE_VERIFY", "handshake"):
        if key.lower() in detail.lower():
            detail = key
            break
    else:
        detail = type(e).__name__
    result["instagram_error"] = f"{_explain(e)} [{detail}] — ipinfo açılıyor ama Instagram açılmıyor: " \
                                "proxy firması ya da hat Instagram'ı engelliyor olabilir"
    return result
