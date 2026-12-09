"""Teşhis: X'in kimlik (ondemand) dosyasını arar ve ne bulduğunu yazar.

Kullanım (sunucuda):  cd ~/xbot && .venv/bin/python -m bot.xprobe [hesap_no]
"""
import asyncio
import os
import sys
from pathlib import Path

import httpx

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
    async with httpx.AsyncClient(proxy=proxy, timeout=30, follow_redirects=True) as s:
        page = await xfix._home_page(s, headers)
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
        print("\n".join(ok[:25]))
        print("\nSONUÇ:", f"BULUNDU {url} indeksler={xfix.best_indices(js)}" if js else "BULUNAMADI")
        if js:
            try:
                g = xfix._Gen(page, js)
                print("Örnek kimlik:", g.generate_transaction_id("POST", "/1.1/onboarding/task.json"))
            except Exception:  # noqa: BLE001
                import traceback
                print("Kimlik üretilemedi:"); traceback.print_exc()


asyncio.run(main())
