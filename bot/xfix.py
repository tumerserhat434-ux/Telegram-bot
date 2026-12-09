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
last_candidates: list = []        # [(url, [indeksler])] teşhis için
hinted_files: list = []           # [(url, js)] kimlik ipucu geçen dosyalar
all_js: dict = {}                 # teşhis: taranan tüm JS (url -> metin)

_URL = "https://abs.twimg.com/responsive-web/client-web/ondemand.s.{}a.js"
_DIRECT = re.compile(r"""ondemand\.s\.([0-9a-f]+)a\.js""")
_NEW = re.compile(r"""[,{](\d+):["']ondemand\.s["']""")
_OLD = re.compile(r"""['"]ondemand\.s['"]\s*:\s*['"](\w+)['"]""")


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


PAGES = ("https://x.com/i/flow/login", "https://x.com/home", "https://x.com/explore", "https://x.com/")


def is_legacy(text: str) -> bool:
    """Eski uygulama (responsive-web) sayfası mı? Kimlik algoritması bu sayfada çalışır."""
    return "responsive-web/client-web" in text or "ondemand.s" in text


async def _fetch_page(session, headers, url) -> bs4.BeautifulSoup:
    r = await session.request(method="GET", url=url, headers=headers, follow_redirects=True)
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


async def _home_page(session, headers, report: list | None = None) -> bs4.BeautifulSoup:
    """Eski uygulamayı (responsive-web) sunan ilk sayfayı döner; yoksa sonuncuyu."""
    page = None
    for url in PAGES:
        try:
            page = await _fetch_page(session, headers, url)
        except Exception as e:  # noqa: BLE001
            if report is not None:
                report.append(f"SAYFA {url}: HATA {e}")
            continue
        text = str(page)
        legacy = is_legacy(text)
        if report is not None:
            report.append(f"SAYFA {url}: {len(text)} B, eski uygulama: {'EVET' if legacy else 'hayır'}, "
                          f"ondemand: {'var' if ondemand_url(text) else 'yok'}")
        if legacy:
            return page
    return page


_JS_ABS = re.compile(r"""https://abs\.twimg\.com/[^"'\s()]+?\.js""")
_JS_REL = re.compile(r"""["'`]((?:\.{1,2}/|/x-web/|/responsive-web/|assets/)[\w\-./]+?\.js)["'`]""")
_IDX = re.compile(r"""\(\s*\w+\[(\d{1,2})\]\s*,\s*16\s*\)""")


def best_indices(js: str) -> list[int]:
    """KEY_BYTE indeksleri: '(x[12],16)' kalıplarının en yoğun kümesi (yanlış eşleşmeleri ayıklar)."""
    ms = list(_IDX.finditer(js))
    best: list = []
    cur: list = []
    for m in ms:
        if cur and m.start() - cur[-1].end() > 400:
            cur = []
        cur.append(m)
        if len(cur) > len(best):
            best = list(cur)
    return [int(m.group(1)) for m in best]


_FRAME_ID = re.compile(r"^loading-x-anim-(\d+)$")


def frames_of(page: bs4.BeautifulSoup) -> list:
    """Sadece loading-x-anim-0..3 (numaralı) kareler, numara sırasıyla."""
    fr = [(int(m.group(1)), el) for el in page.select("[id^='loading-x-anim']")
          if (m := _FRAME_ID.match(el.get("id", "")))]
    return [el for _, el in sorted(fr, key=lambda t: t[0])]


def frame_rows(frame) -> list[list[int]]:
    """Karedeki eğri yolunu (içinde 'C' olan en uzun path) sayı satırlarına çevirir."""
    paths = [p.get("d", "") for p in frame.find_all("path")]
    paths = [d for d in paths if "C" in d]
    if not paths:
        raise Exception(f"karede eğri yolu yok ({frame.get('id')})")
    d = max(paths, key=len)
    return [[int(x) for x in re.sub(r"[^\d]+", " ", part).strip().split()] for part in d.split("C")[1:]]


def js_from_indices(idx: list[int]) -> str:
    return "".join(f"(a[{i}],16)" for i in idx)


class _Gen(_XCT):
    def get_frames(self, home_page_response):
        return frames_of(home_page_response)

    def get_2d_array(self, key_bytes, home_page_response, frames=None):
        frames = frames if frames is not None else self.get_frames(home_page_response)
        if len(frames) < 4:
            raise Exception(f"animasyon karesi eksik ({len(frames)})")
        return frame_rows(frames[key_bytes[5] % 4])

    def get_indices(self, ondemand_file_response):
        idx = best_indices(str(ondemand_file_response))
        if len(idx) < 2:
            raise Exception("Couldn't get KEY_BYTE indices")
        return idx[0], idx[1:]


_HINTS = ("loading-x-anim", "twitter-site-verification", "obfiowerehiring")


def _candidates(js_url: str, ref: str) -> list[str]:
    """Göreli JS yolunu olası tam adreslere çevirir (Vite: site köküne göre, eski: dosyaya göre)."""
    from urllib.parse import urljoin
    if ref.startswith("http"):
        return [ref]
    out = [urljoin(js_url, ref)]
    m = re.match(r"(https://abs\.twimg\.com/(?:x-web/x-web|responsive-web/client-web[^/]*)/)", js_url)
    if m:
        out.insert(0, urljoin(m.group(1), ref.lstrip("./") if not ref.startswith("../") else ref))
    return list(dict.fromkeys(out))


async def find_ondemand(session, headers, page_text: str, report: list | None = None, limit: int = 250):
    """Kimlik kodunu içeren JS'i bulur: (js_text, url) ya da (None, None)."""
    headers = {**headers, "Referer": "https://x.com/", "Origin": "https://x.com"}
    url = ondemand_url(page_text)
    if url:
        r = await session.request(method="GET", url=url, headers=headers)
        if report is not None:
            report.append(f"ondemand (sayfadan) HTTP {r.status_code} {url} -> {len(best_indices(r.text))} indeks")
        if best_indices(r.text):
            return r.text, url
    queue = list(dict.fromkeys(_JS_ABS.findall(page_text)))
    last_candidates.clear()
    hinted_files.clear()
    all_js.clear()
    seen: set = set()
    best = (0, None, None)
    hinted = None
    while queue and len(seen) < limit:
        queue.sort(key=lambda u: ("messages-" in u or "/i18n" in u, ))   # dil dosyaları en sona
        js_url = queue.pop(0)
        if js_url in seen:
            continue
        seen.add(js_url)
        try:
            r = await session.request(method="GET", url=js_url, headers=headers)
            js = r.text if r.status_code == 200 else ""
            code = r.status_code
        except Exception as e:  # noqa: BLE001
            if report is not None:
                report.append(f"HATA {js_url}: {e}")
            continue
        if js:
            all_js[js_url] = js
        od = ondemand_url(js)
        idx = best_indices(js)
        hint = [h for h in _HINTS if h in js]
        if report is not None:
            report.append(f"HTTP {code} {len(js):>8} B  indeks:{len(idx):>2} {'İPUCU:' + ','.join(hint) if hint else ''}"
                          f"{' ondemand ' + od if od else ''}  {js_url}")
        if len(idx) >= 2:
            last_candidates.append((js_url, idx))
        if hint:
            hinted_files.append((js_url, js))
            _dump("x_txn_" + js_url.rsplit("/", 1)[-1], js)
        if hint and hinted is None:
            hinted = (js, js_url)
        if od and od not in seen:
            queue.insert(0, od)
        score = len(idx) + (10 if hint else 0)
        if idx and score > best[0]:
            best = (score, js, js_url)
            if len(idx) >= 4 and (hint or "ondemand" in js_url):
                break
        if code == 200:
            refs = _JS_ABS.findall(js) + [c for m in _JS_REL.findall(js) for c in _candidates(js_url, m)]
            for ref in refs:
                if ref not in seen and ref.startswith("https://abs.twimg.com/") and ref not in queue:
                    queue.append(ref)
    if best[1] and len(best_indices(best[1])) >= 2:
        return best[1], best[2]
    return None, None


async def _init(self, session, headers):
    global last_problem
    headers = dict(headers)
    headers.setdefault("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                                     "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
    report: list = []
    page = await _home_page(session, headers, report)
    text = str(page)
    js, url = await find_ondemand(session, headers, text, report)
    _dump("x_probe.txt", "\n".join(report))
    if not js:
        _dump("x_home.html", text)
        last_problem = "ondemand.s bulunamadı"
        raise Exception("X kimlik dosyası (ondemand.s) bulunamadı; X sayfa yapısı değişmiş. "
                        "Rapor: data/debug/x_probe.txt")
    try:
        self._xct = _Gen(page, js)
    except Exception as e:  # noqa: BLE001
        log.exception("X kimliği üretilemedi (%s)", url)
        _dump("x_home.html", text)
        _dump("x_ondemand.js", js)
        last_problem = str(e)
        raise Exception(f"X kimliği üretilemedi: {e}. Sayfalar data/debug/ içine kaydedildi.") from e
    self.home_page_response = page
    last_problem = None
    log.info("X-Client-Transaction-Id üreticisi hazır (%s)", url)


def _generate(self, method, path, *a, **k):
    return self._xct.generate_transaction_id(method=method, path=path)


_tr.ClientTransaction.init = _init
_tr.ClientTransaction.generate_transaction_id = _generate
