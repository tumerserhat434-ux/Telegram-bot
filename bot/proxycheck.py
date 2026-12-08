"""Proxy testi: çalışıyor mu, hangi IP/ülke, ne kadar hızlı, IP sabit mi, X'e erişiyor mu."""
import time

import httpx

TIMEOUT = 12
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 14_6_1) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.5 Safari/605.1.15")


def _flag(cc: str) -> str:
    cc = (cc or "").upper()
    return "".join(chr(0x1F1E6 + ord(c) - 65) for c in cc) if len(cc) == 2 and cc.isalpha() else ""


def _explain(e: Exception) -> str:
    s = str(e)
    if "407" in s:
        return "Proxy kullanıcı adı veya şifresi hatalı (407)"
    if isinstance(e, httpx.TimeoutException):
        return "Proxy yanıt vermiyor (zaman aşımı)"
    if isinstance(e, httpx.ProxyError):
        return "Proxy'ye bağlanılamadı (IP, port veya biçim yanlış olabilir)"
    if isinstance(e, httpx.ConnectError):
        return "Bağlantı kurulamadı"
    return f"{type(e).__name__}: {s[:120]}"


async def test_proxy(proxy: str) -> dict:
    result = {"ok": False, "proxy": bool(proxy)}
    async with httpx.AsyncClient(proxy=proxy or None, timeout=TIMEOUT, headers={"User-Agent": UA},
                                 follow_redirects=True) as s:
        t0 = time.monotonic()
        try:
            r = await s.get("https://ipinfo.io/json")
            r.raise_for_status()
            info = r.json()
        except Exception as e:  # noqa: BLE001
            try:
                r = await s.get("https://api.ipify.org?format=json")
                r.raise_for_status()
                info = {"ip": r.json().get("ip")}
            except Exception:  # noqa: BLE001
                result["error"] = _explain(e)
                return result
        result.update(ok=True, latency_ms=int((time.monotonic() - t0) * 1000), ip=info.get("ip"),
                      country=info.get("country", ""), flag=_flag(info.get("country", "")),
                      city=info.get("city", ""), org=info.get("org", ""))
        try:
            r = await s.get("https://api.ipify.org?format=json")
            ip2 = r.json().get("ip")
            if ip2 and result["ip"] and ip2 != result["ip"]:
                result.update(rotating=True, ip2=ip2)
        except Exception:  # noqa: BLE001
            pass
        try:
            r = await s.get("https://x.com/")
            result["x"] = "limited" if r.status_code == 429 else ("ok" if r.status_code < 500 else f"HTTP {r.status_code}")
        except Exception as e:  # noqa: BLE001
            result["x"] = "fail"
            result["x_error"] = _explain(e)
    return result
