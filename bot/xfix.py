"""twikit 2.3.3 yaması: X-Client-Transaction-Id.

X her isteğin başlığında geçerli bir X-Client-Transaction-Id istiyor; geçersizse 403
(Cloudflare tarzı HTML sayfa) döner. twikit 2.3.3'ün üreticisi eskidi:
  - logged-out x.com ana sayfası artık hafif bir tanıtım sayfası, gerekli JS haritası /home'da,
  - ondemand.s dosya adı yeni biçimde yazılıyor,
  - kimlik hesabı değişti (kare süresi yuvarlama, renk sınırlama).
Bu yama twikit'in üreticisini güncel `xclienttransaction` kütüphanesiyle değiştirir.
Başarısız olursa sahte kimlik ÜRETMEZ (X 403 verir), sayfaları data/debug/ içine kaydedip
anlaşılır hata fırlatır.
"""
import logging
import re
from pathlib import Path

import bs4
from twikit.x_client_transaction import transaction as _tr
from x_client_transaction import ClientTransaction as _XCT
from x_client_transaction.utils import get_migration_form, get_migration_url

log = logging.getLogger(__name__)
DEBUG_DIR: Path | None = None      # main.py ayarlar
last_problem: str | None = None

_URL = "https://abs.twimg.com/responsive-web/client-web/ondemand.s.{}a.js"
_DIRECT = re.compile(r"""ondemand\.s\.([0-9a-f]+)a\.js""")
_NEW = re.compile(r"""[,{](\d+):["']ondemand\.s["']""")
_OLD = re.compile(r"""['"]ondemand\.s['"]\s*:\s*['"](\w+)['"]""")
_SCRIPTS = re.compile(r"""https://abs\.twimg\.com/responsive-web/client-web[^"'\s]*/(?:main|runtime|vendor)[^"'\s]*\.js""")


def ondemand_url(text: str) -> str | None:
    m = _DIRECT.search(text)
    if m:
        return _URL.format(m.group(1))
    m = _NEW.search(text)
    if m:
        h = re.search(r'[,{]%s:"([0-9a-f]+)"' % m.group(1), text)
        if h:
            return _URL.format(h.group(1))
    m = _OLD.search(text)
    return _URL.format(m.group(1)) if m else None


def _dump(name: str, text: str):
    if not DEBUG_DIR:
        return
    try:
        DEBUG_DIR.mkdir(parents=True, exist_ok=True)
        (DEBUG_DIR / name).write_text(text[:5_000_000], encoding="utf-8", errors="replace")
    except OSError:
        pass


async def _home_page(session, headers) -> bs4.BeautifulSoup:
    r = await session.request(method="GET", url="https://x.com/home", headers=headers, follow_redirects=True)
    page = bs4.BeautifulSoup(r.content, "html.parser")
    mig = get_migration_url(page)
    if mig:
        r = await session.request(method="GET", url=mig.group(0), headers=headers, follow_redirects=True)
        page = bs4.BeautifulSoup(r.content, "html.parser")
    form = get_migration_form(page)
    if form:
        r = await session.request(method=form["method"], url=form["url"], data=form["data"], headers=headers,
                                  follow_redirects=True)
        page = bs4.BeautifulSoup(r.content, "html.parser")
    return page


async def _init(self, session, headers):
    global last_problem
    headers = dict(headers)
    headers.setdefault("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                                     "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
    page = await _home_page(session, headers)
    text = str(page)
    url = ondemand_url(text)
    if not url:   # harita ana JS dosyalarına taşınmış olabilir
        for js_url in dict.fromkeys(_SCRIPTS.findall(text)):
            try:
                js = (await session.request(method="GET", url=js_url, headers=headers)).text
            except Exception:  # noqa: BLE001
                continue
            url = ondemand_url(js)
            if url:
                break
    if not url:
        _dump("x_home.html", text)
        last_problem = "ondemand.s bulunamadı"
        raise Exception("X kimlik dosyası (ondemand.s) bulunamadı; X sayfa yapısı değişmiş. "
                        "Sayfa data/debug/x_home.html içine kaydedildi.")
    js = await session.request(method="GET", url=url, headers=headers)
    try:
        self._xct = _XCT(page, js.text)
    except Exception as e:  # noqa: BLE001
        _dump("x_home.html", text)
        _dump("x_ondemand.js", js.text)
        last_problem = str(e)
        raise Exception(f"X kimliği üretilemedi: {e}. Sayfalar data/debug/ içine kaydedildi.") from e
    self.home_page_response = page
    last_problem = None
    log.info("X-Client-Transaction-Id üreticisi hazır (%s)", url.rsplit("/", 1)[-1])


def _generate(self, method, path, *a, **k):
    return self._xct.generate_transaction_id(method=method, path=path)


_tr.ClientTransaction.init = _init
_tr.ClientTransaction.generate_transaction_id = _generate
