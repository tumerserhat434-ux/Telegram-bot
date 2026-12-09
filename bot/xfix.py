"""twikit 2.3.3 yaması: X, ana sayfadaki 'ondemand.s' dosya adının yazılışını değiştirdi.

Eski:  "ondemand.s":"abc123"
Yeni:  ,20113:"ondemand.s" ... ,20113:"abc123"
twikit sadece eskiyi tanıdığı için girişte "Couldn't get KEY_BYTE indices" hatası veriyordu.
Bu yama ikisini de tanır.
"""
import re

from twikit.x_client_transaction import transaction as _tr

_OLD = re.compile(r"""['"]ondemand\.s['"]\s*:\s*['"](\w+)['"]""")
_NEW = re.compile(r""",(\d+):["']ondemand\.s["']""")
_URL = "https://abs.twimg.com/responsive-web/client-web/ondemand.s.{}a.js"


def ondemand_url(page: str) -> str | None:
    m = _NEW.search(page)
    if m:
        h = re.search(r',%s:"([0-9a-f]+)"' % m.group(1), page)
        if h:
            return _URL.format(h.group(1))
    m = _OLD.search(page)
    return _URL.format(m.group(1)) if m else None


async def _get_indices(self, home_page_response, session, headers):
    response = self.validate_response(home_page_response) or self.home_page_response
    url = ondemand_url(str(response))
    indices = []
    if url:
        r = await session.request(method="GET", url=url, headers=headers)
        indices = [int(m.group(2)) for m in _tr.INDICES_REGEX.finditer(str(r.text))]
    if not indices:
        raise Exception("Couldn't get KEY_BYTE indices (X sayfa yapısını değiştirmiş olabilir; twikit güncellemesi gerekebilir)")
    return indices[0], indices[1:]


_tr.ClientTransaction.get_indices = _get_indices
