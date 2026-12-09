"""twikit 2.3.3 yaması: X-Client-Transaction-Id üretimi.

X ana sayfasının ve 'ondemand.s' JS dosyasının yapısını değiştirdi; twikit girişte
"Couldn't get KEY_BYTE indices" hatası verip hiç bağlanmıyordu. Bu yama:
  1. ondemand.s dosyasını eski ve yeni biçimde, ayrıca doğrudan adresinden bulur,
  2. indeksleri daha esnek arar (uzun değişken adları),
  3. yine de olmazsa girişi ENGELLEMEZ: rastgele bir kimlikle devam eder ve
     X'in döndürdüğü sayfaları data/debug/ içine kaydeder (sorunu incelemek için).
"""
import base64
import logging
import os
import re
from pathlib import Path

from twikit.x_client_transaction import transaction as _tr
from twikit.x_client_transaction.utils import handle_x_migration

log = logging.getLogger(__name__)
DEBUG_DIR: Path | None = None      # main.py ayarlar
last_problem: str | None = None    # son hata (durum ekranı için)

_OLD = re.compile(r"""['"]ondemand\.s['"]\s*:\s*['"](\w+)['"]""")
_NEW = re.compile(r"""[,{](\d+):["']ondemand\.s["']""")
_DIRECT = re.compile(r"""ondemand\.s\.([0-9a-f]+)a\.js""")
_IDX = re.compile(r"""\(\w+\[(\d{1,3})\],\s*16\)""")
_URL = "https://abs.twimg.com/responsive-web/client-web/ondemand.s.{}a.js"


def ondemand_url(page: str) -> str | None:
    m = _DIRECT.search(page)
    if m:
        return _URL.format(m.group(1))
    m = _NEW.search(page)
    if m:
        h = re.search(r'[,{]%s:"([0-9a-f]+)"' % m.group(1), page)
        if h:
            return _URL.format(h.group(1))
    m = _OLD.search(page)
    return _URL.format(m.group(1)) if m else None


def find_indices(js: str) -> list[int]:
    return [int(m.group(1)) for m in _IDX.finditer(js)]


def _dump(name: str, text: str):
    if not DEBUG_DIR:
        return
    try:
        DEBUG_DIR.mkdir(parents=True, exist_ok=True)
        (DEBUG_DIR / name).write_text(text[:3_000_000], encoding="utf-8", errors="replace")
    except OSError:
        pass


async def _get_indices(self, home_page_response, session, headers):
    page = str(self.validate_response(home_page_response) or self.home_page_response)
    url = ondemand_url(page)
    if not url:
        _dump("x_home.html", page)
        raise Exception("X ana sayfasında ondemand.s dosyası bulunamadı")
    r = await session.request(method="GET", url=url, headers=headers)
    indices = find_indices(str(r.text))
    if not indices:
        _dump("x_home.html", page)
        _dump("x_ondemand.js", str(r.text))
        raise Exception(f"ondemand.s içinde KEY_BYTE indeksleri bulunamadı (HTTP {r.status_code})")
    return indices[0], indices[1:]


_orig_init = _tr.ClientTransaction.init
_orig_generate = _tr.ClientTransaction.generate_transaction_id


async def _init(self, session, headers):
    global last_problem
    self._fallback = False
    try:
        await _orig_init(self, session, headers)
        last_problem = None
    except Exception as e:  # noqa: BLE001
        last_problem = str(e)
        log.warning("X-Client-Transaction-Id üretilemedi, rastgele kimlikle devam: %s", e)
        self._fallback = True
        if not self.home_page_response:
            try:
                self.home_page_response = await handle_x_migration(session, headers)
            except Exception:  # noqa: BLE001
                pass
        if not self.home_page_response:
            self.home_page_response = True   # tekrar tekrar denemesin


def _generate(self, method, path, *a, **k):
    if getattr(self, "_fallback", False):
        return base64.b64encode(os.urandom(70)).decode().rstrip("=")
    return _orig_generate(self, method, path, *a, **k)


_tr.ClientTransaction.get_indices = _get_indices
_tr.ClientTransaction.init = _init
_tr.ClientTransaction.generate_transaction_id = _generate
