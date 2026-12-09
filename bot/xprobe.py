"""Teşhis: X'in kimlik (ondemand) dosyasını arar ve ne bulduğunu yazar.

Kullanım (sunucuda):  cd ~/xbot && .venv/bin/python -m bot.xprobe [hesap_no]
"""
import asyncio
import os
import sys
from pathlib import Path

import httpx

from twikit.constants import TOKEN

from .db import DB
from .utils import mask_proxy, normalize_proxy
from . import xfix


async def main():
    data = Path(os.getenv("DATA_DIR", "data"))
    db = DB(data / "bot.db")
    aid = int(sys.argv[1]) if len(sys.argv) > 1 else (db.accounts()[0]["id"] if db.accounts() else None)
    row = db.account(aid) if aid else None
    proxy = normalize_proxy(row["proxy"]) if row and row["proxy"] else None
    print(f"Hesap: {aid}  proxy: {mask_proxy(proxy) or 'yok'}")
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                             "Chrome/131.0.0.0 Safari/537.36", "Accept-Language": "tr-TR,tr;q=0.9"}
    cookies = {}
    if row:
        try:
            from .secret import Vault
            v = Vault(data)
            at = db.get(f"acc{aid}.x_auth_token", "")
            if at:
                cookies = {"auth_token": v.dec(at), "ct0": v.dec(db.get(f"acc{aid}.x_ct0", ""))}
        except Exception as e:  # noqa: BLE001
            print("çerez okunamadı:", e)
    print("çerez:", "auth_token VAR" if cookies.get("auth_token") else "yok (giriş yapılmamış sayfa denenecek)")
    async with httpx.AsyncClient(proxy=proxy, timeout=30, follow_redirects=True,
                                 cookies={k: v for k, v in cookies.items() if v}) as s:
        pr: list = []
        page = await xfix._home_page(s, headers, pr)
        print("\n".join(pr))
        if page is None:
            print("Hiçbir X sayfası açılamadı (proxy/ağ sorunu).")
            return
        text = str(page)
        print(f"Ana sayfa: {len(text)} B, başlık: {page.title.string if page.title else '?'}")
        print("anahtar (meta):", bool(page.select_one("meta[name='twitter-site-verification']")),
              "| animasyon kareleri:", [el.get("id") for el in page.select("[id^='loading-x-anim']")])
        for f in xfix.frames_of(page):
            try:
                rows = xfix.frame_rows(f)
                print(f"  {f.get('id')}: {len(rows)} satır, ilk satır {len(rows[0]) if rows else 0} sayı")
            except Exception as e:  # noqa: BLE001
                print(f"  {f.get('id')}: HATA {e}")
        report: list = []
        js, url = await xfix.find_ondemand(s, headers, text, report)
        ok = [r for r in report if r.startswith("HTTP 200") or "İPUCU" in r or "ondemand" in r]
        bad = [r for r in report if r not in ok]
        print(f"Taranan: {len(report)} dosya, başarılı: {len(ok)}, başarısız: {len(bad)}")
        print("--- başarısızlardan örnek:"); print("\n".join(bad[:5]))
        print("--- başarılılar (indeks / ipucu olanlar önce):")
        ok.sort(key=lambda r: ("İPUCU" not in r, "indeks: 0" in r))
        print("\n".join(ok[:4]))
        print("\nSONUÇ:", f"BULUNDU {url} indeksler={xfix.best_indices(js)}" if js else "BULUNAMADI")
        if len(sys.argv) > 2 and sys.argv[2] == "kod2":
            import re
            words = {"SHA-256": 3, "botox": 4, "obfiowerehiring": 2, "ransaction-id": 3, "ransaction-Id": 3}
            print(f"Taranan dosya: {len(xfix.all_js)}")
            for w, maxn in words.items():
                n = 0
                for u, code in xfix.all_js.items():
                    for m in re.finditer(re.escape(w), code):
                        if n >= maxn:
                            break
                        n += 1
                        a, b = max(0, m.start() - 300), m.end() + 300
                        print(f"\n--- {w} | {u.rsplit('/', 1)[-1]} @{m.start()}:\n" + code[a:b].replace("\n", " "))
                total = sum(c.count(w) for c in xfix.all_js.values())
                files = [u.rsplit('/', 1)[-1] for u, c in xfix.all_js.items() if w in c]
                print(f"=== {w}: toplam {total}, dosyalar: {files[:6]}")
            return
        if len(sys.argv) > 2 and sys.argv[2] == "kod":
            import re
            for u, code in xfix.hinted_files:
                if "twitter-site-verification" not in code:
                    continue
                print(f"\n===== {u.rsplit('/', 1)[-1]} ({len(code)} B)")
                for word in ("twitter-site-verification", "loading-x-anim"):
                    for m in list(re.finditer(re.escape(word), code))[:2]:
                        a, b = max(0, m.start() - 350), m.end() + 350
                        print(f"--- {word} @{m.start()}:\n" + code[a:b].replace("\n", " "))
                pats = {"x[n],16": r"\[(\d{1,2})\]\s*,\s*16\)", "x[n]%16": r"\[(\d{1,2})\]\s*%\s*16",
                        ",16)": r",\s*16\)", "%16": r"%\s*16\b", "parseInt": r"parseInt"}
                print("--- kalıp sayıları:", {k: len(re.findall(v, code)) for k, v in pats.items()})
            return
        if not js:
            return
        print("Aday indeksler:", xfix.last_candidates[:8])
        # gerçek deneme: X'e giriş başlatma isteği at, cevabı karşılaştır
        try:
            g = await s.post("https://api.x.com/1.1/guest/activate.json",
                             headers={**headers, "authorization": f"Bearer {TOKEN}"})
            guest = g.json().get("guest_token")
        except Exception as e:  # noqa: BLE001
            print("guest token alınamadı:", e); return
        print("guest token:", "var" if guest else f"YOK ({g.status_code} {g.text[:120]})")

        async def attempt(tid, label):
            r = await s.post("https://api.x.com/1.1/onboarding/task.json?flow_name=login", json={
                "input_flow_data": {"flow_context": {"debug_overrides": {}, "start_location": {"location": "splash_screen"}}},
                "subtask_versions": {}}, headers={**headers, "authorization": f"Bearer {TOKEN}", "x-guest-token": guest or "",
                "content-type": "application/json", "x-client-transaction-id": tid, "x-twitter-active-user": "yes",
                "x-twitter-client-language": "tr", "origin": "https://x.com", "referer": "https://x.com/"})
            body = " ".join(r.text[:110].split())
            print(f"  {label:<28} HTTP {r.status_code}  {body}")
            return r.status_code == 200

        import base64
        print("Deneme (200 = X kimliği kabul etti):")
        await attempt(base64.b64encode(os.urandom(70)).decode().rstrip("="), "rastgele kimlik (kontrol)")
        tried = set()
        for url_, idx in [(url, xfix.best_indices(js))] + xfix.last_candidates:
            if tuple(idx) in tried or len(tried) >= 8:
                continue
            tried.add(tuple(idx))
            try:
                tid = xfix._Gen(page, xfix.js_from_indices(idx)).generate_transaction_id("POST", "/1.1/onboarding/task.json")
            except Exception as e:  # noqa: BLE001
                print(f"  {str(idx):<28} üretilemedi: {e}"); continue
            if await attempt(tid, str(idx)):
                print(f"\n✅ ÇALIŞAN: {idx}  ({url_.rsplit('/', 1)[-1]})")
                break


asyncio.run(main())
