"""Gerçek tarayıcıyla (Playwright + Chromium) X girişi.

X, giriş yapmamış ziyaretçilere yeni bir site sunuyor ve twikit'in kullandığı güvenlik kimliği
(X-Client-Transaction-Id) yöntemi orada çalışmıyor. Burada girişi gerçek bir tarayıcı yapar
(kimliği X'in kendi kodu hesaplar), sonra oturum çerezleri (auth_token, ct0) twikit'e verilir.
Giriş yapılmış oturumda X eski uygulamayı sunduğu için twikit gerisini halleder.

Kod/ek bilgi isterse `ask(kind, prompt)` ile Telegram'dan sorulur (kind: email | 2fa | alt).
"""
import asyncio
import logging
import re
import time
from pathlib import Path
from urllib.parse import unquote, urlsplit

log = logging.getLogger(__name__)
DEBUG_DIR: Path | None = None
on_screenshot = None           # async def (png_path, caption): main.py Telegram'a gönderir
BASE = "https://x.com"
TOTAL_TIMEOUT = 25 * 60        # kod beklemeleri dahil
STEP_TIMEOUT = 45              # bir ekranın değişmesini bekleme

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")


class BrowserLoginError(Exception):
    def __init__(self, msg, retry_after: int | None = None):
        super().__init__(msg)
        self.retry_after = retry_after     # sn: bu kadar beklemeden tekrar deneme


def available() -> bool:
    import importlib.util
    return importlib.util.find_spec("playwright") is not None


def _proxy_arg(proxy: str | None):
    if not proxy:
        return None
    u = urlsplit(proxy)
    arg = {"server": f"{u.scheme}://{u.hostname}:{u.port}"}
    if u.username:
        arg["username"] = unquote(u.username)
        arg["password"] = unquote(u.password or "")
    return arg


_WRONG = re.compile(r"(yanlış şifre|wrong password|şifre yanlış|incorrect|hatalı)", re.I)
_LOCKED = re.compile(r"(arkose|captcha|bulmaca|robot olmadığını|verify you are human)", re.I)
_CODE = re.compile(r"(kod|code|doğrulama|confirmation|verification|onay)", re.I)
_TOTP = re.compile(r"(kimlik doğrulama uygulama|authentication app|authenticator|iki aşamalı|two-factor|2fa)", re.I)
_RESTRICTED = re.compile(r"(geçici olarak kısıtla|temporarily (restricted|limited)|daha sonra tekrar dene|try again later|"
                         r"çok fazla deneme|too many attempts)", re.I)
_ALT = re.compile(r"(telefon|e-posta|phone|email|kullanıcı adı|username)", re.I)


async def _visible_text(page, limit=600) -> str:
    try:
        t = await page.locator("body").inner_text(timeout=5000)
    except Exception:  # noqa: BLE001
        return ""
    return " ".join(t.split())[:limit]


_events: list = []
_SIZES = [(1366, 768), (1440, 900), (1536, 864), (1280, 800), (1600, 900), (1920, 1080), (1280, 720)]
_xvfb = None


def _ensure_display() -> str | None:
    """Sunucuda sanal ekran (Xvfb) başlatır: Chrome gerçek pencereyle çalışır, 'headless' izi kalmaz."""
    global _xvfb
    import os
    import shutil
    import subprocess
    if os.environ.get("DISPLAY"):
        return os.environ["DISPLAY"]
    if not shutil.which("Xvfb"):
        return None
    if _xvfb is None or _xvfb.poll() is not None:
        _xvfb = subprocess.Popen(["Xvfb", ":99", "-screen", "0", "1920x1200x24", "-nolisten", "tcp"],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.5)
    return ":99"


async def _dump(page, name, caption=""):
    if not DEBUG_DIR:
        return
    try:
        DEBUG_DIR.mkdir(parents=True, exist_ok=True)
        png = DEBUG_DIR / f"{name}.png"
        await page.screenshot(path=str(png))
        (DEBUG_DIR / f"{name}.html").write_text(await page.content(), encoding="utf-8")
        (DEBUG_DIR / f"{name}.log").write_text(f"URL: {page.url}\n" + "\n".join(_events[-80:]), encoding="utf-8")
        if on_screenshot:
            info = f"Sayfa: {page.url}\n" + "\n".join(_events[-6:])
            await on_screenshot(png, (caption + "\n" + info)[:1000])
    except Exception:  # noqa: BLE001
        log.exception("tarayıcı dökümü alınamadı")


async def _submit(page, field):
    try:
        await field.press("Enter", timeout=5000)
    except Exception:  # noqa: BLE001
        pass
    await asyncio.sleep(0.8)
    # Enter yetmezse görünür "İleri / Giriş yap / Doğrula" düğmesine bas
    for label in ("İleri", "Next", "Giriş yap", "Log in", "Doğrula", "Verify", "Onayla", "Confirm", "Gönder", "Submit"):
        btn = page.get_by_role("button", name=re.compile(rf"^\s*{label}\s*$", re.I))
        try:
            if await btn.count() and await btn.first.is_visible() and await btn.first.is_enabled():
                await btn.first.click(timeout=3000)
                return
        except Exception:  # noqa: BLE001
            continue


async def _type(field, value):
    try:
        await field.click(timeout=5000)
    except Exception:  # noqa: BLE001
        await field.focus()
    await field.fill("", timeout=5000)
    await field.type(value, delay=45, timeout=30000)


_USABLE_JS = """e => {
  if (e.disabled || e.readOnly || e.closest('[inert],[aria-hidden="true"],[hidden]')) return false;
  const r = e.getBoundingClientRect(), st = getComputedStyle(e);
  return r.width > 2 && r.height > 2 && st.visibility !== 'hidden' && st.display !== 'none' && st.opacity !== '0';
}"""


async def _visible(page, selector):
    """Görünür ve KULLANILABİLİR (inert/gizli/kapalı olmayan) ilk alan."""
    loc = page.locator(selector)
    for i in range(await loc.count()):
        el = loc.nth(i)
        try:
            if await el.is_visible() and await el.evaluate(_USABLE_JS):
                return el
        except Exception:  # noqa: BLE001
            continue
    return None


async def login(user: str, email: str | None, password: str, totp: str | None, proxy: str | None, ask,
                profile_dir: Path | None = None) -> dict:
    """Başarılıysa x.com çerezlerini {ad: değer} olarak döner."""
    from playwright.async_api import async_playwright

    deadline = time.time() + TOTAL_TIMEOUT
    async with async_playwright() as pw:
        import os
        exe = os.getenv("XBOT_CHROMIUM") or None
        display = _ensure_display()
        headed = display is not None
        seed = sum(map(ord, str(profile_dir or user)))
        w, h = _SIZES[seed % len(_SIZES)]
        opts = dict(headless=not headed, proxy=_proxy_arg(proxy), executable_path=exe,
                    args=["--disable-blink-features=AutomationControlled", "--no-sandbox",
                          f"--window-size={w},{h + 120}", "--lang=tr-TR"],
                    ignore_default_args=["--enable-automation"],
                    env={**os.environ, **({"DISPLAY": display} if display else {})})
        ctx_opts = dict(locale="tr-TR", timezone_id="Europe/Istanbul", viewport={"width": w, "height": h})
        if not headed:
            ctx_opts["user_agent"] = UA      # ekransızda "HeadlessChrome" kimliğini gizle
        channel = None if (exe or headed) else "chromium"
        log.info("Tarayıcı girişi: %s, %dx%d", "ekranlı (Xvfb)" if headed else "ekransız", w, h)
        if profile_dir:
            # Kalıcı profil: X her denemede AYNI cihazı görür (çerezler, depolama korunur)
            profile_dir.mkdir(parents=True, exist_ok=True)
            try:
                browser = await pw.chromium.launch_persistent_context(str(profile_dir), channel=channel, **opts, **ctx_opts)
            except Exception:  # noqa: BLE001
                browser = await pw.chromium.launch_persistent_context(str(profile_dir), **opts, **ctx_opts)
        else:
            try:
                browser = await pw.chromium.launch(channel=channel, **opts)
            except Exception:  # noqa: BLE001
                browser = await pw.chromium.launch(**opts)
        _events.clear()
        try:
            ctx = browser if profile_dir else await browser.new_context(**ctx_opts)
            await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined})")
            page = ctx.pages[0] if profile_dir and ctx.pages else await ctx.new_page()
            page.on("console", lambda m: m.type in ("error", "warning") and _events.append(f"konsol {m.type}: {m.text[:200]}"))
            page.on("pageerror", lambda e: _events.append(f"JS hatası: {str(e)[:200]}"))
            page.on("requestfailed", lambda r: _events.append(f"istek başarısız: {r.url[:120]} ({r.failure})"))
            page.on("response", lambda r: r.status >= 400 and _events.append(f"HTTP {r.status}: {r.url[:120]}"))
            await page.goto(BASE + "/i/flow/login", wait_until="domcontentloaded", timeout=60000)

            user_done = password_done = False
            last_screen, same = "", 0
            try:
                while time.time() < deadline:
                    cookies = {c["name"]: c["value"] for c in await ctx.cookies(BASE)}
                    if cookies.get("auth_token"):
                        # ct0 bazen bir sonraki istekte gelir
                        if not cookies.get("ct0"):
                            await page.goto(BASE + "/home", wait_until="domcontentloaded", timeout=60000)
                            await asyncio.sleep(2)
                            cookies = {c["name"]: c["value"] for c in await ctx.cookies(BASE)}
                        return cookies

                    await asyncio.sleep(1.2)
                    text = await _visible_text(page)
                    if _RESTRICTED.search(text):
                        await _dump(page, "browser_restricted", "⛔ X girişi geçici olarak kısıtladı:")
                        raise BrowserLoginError(
                            "X bu hesap için girişi geçici olarak kısıtladı (çok fazla giriş denemesi). "
                            "Bot 3 saat hiç denemeyecek. Bu sürede telefondan da bu hesapla giriş deneme; "
                            "süre dolunca kendisi bir kez dener.", retry_after=3 * 3600)
                    if _LOCKED.search(text) or await page.locator("iframe[src*='arkose'], iframe[title*='challenge' i]").count():
                        await _dump(page, "browser_captcha", "🧩 X bulmaca istiyor:")
                        raise BrowserLoginError("X bulmaca (captcha) istiyor. Telefondan bir kez x.com'a bu hesapla gir, "
                                                "sonra tekrar dene. Olmazsa çerezle giriş yap.")
                    if password_done and _WRONG.search(text):
                        await _dump(page, "browser_wrong")
                        raise BrowserLoginError("X: şifre yanlış. Panelden bilgileri kontrol et.")

                    pw_field = await _visible(page, "input[type=password]")
                    text_field = await _visible(page, "input[autocomplete=username], input[name=text], "
                                                      "input[autocomplete=one-time-code], input[inputmode=numeric], "
                                                      "input[data-testid=ocfEnterTextTextInput], input[type=text], input[type=email], input[type=tel]")

                    screen = (bool(pw_field), bool(text_field), text[:200])
                    same = same + 1 if screen == last_screen else 0
                    last_screen = screen
                    if same >= int(STEP_TIMEOUT / 1.2):
                        await _dump(page, "browser_stuck", "🖥 Giriş ekranı ilerlemedi, tarayıcının gördüğü:")
                        problems = [e for e in _events if not e.startswith("konsol warning")][:3]
                        raise BrowserLoginError(f"Giriş ekranı ilerlemedi. Ekranda: “{text[:250]}”"
                                                + ("\n" + "\n".join(problems) if problems else ""))
                    if same:                   # ekran değişmedi: arada bir yeniden gönder, yeni şey yazma
                        if same % 8 == 0:
                            f = pw_field or text_field
                            if f:
                                await _submit(page, f)
                        continue

                    if pw_field and not password_done:
                        await _type(pw_field, password)
                        await _submit(page, pw_field)
                        password_done = True
                        continue
                    if not text_field:
                        continue
                    is_user_box = await text_field.evaluate("e => e.dataset.xbot === 'user' || e.autocomplete === 'username'")
                    if user_done and is_user_box:
                        continue        # hâlâ kullanıcı adı kutusu: yeni soru değil, ekranın değişmesini bekle
                    if not user_done:
                        await text_field.evaluate("e => { e.dataset.xbot = 'user' }")
                        await _type(text_field, user)
                        await _submit(page, text_field)
                        user_done = True
                        continue
                    # kullanıcı adından sonra gelen metin kutusu: ek bilgi ya da kod
                    low = text.lower()
                    if _CODE.search(low) and not ("telefon numaran" in low and "kullanıcı adın" in low):
                        if totp and _TOTP.search(low):
                            import pyotp
                            value = pyotp.TOTP(totp.replace(" ", "")).now()
                        else:
                            kind = "2fa" if _TOTP.search(low) else "email"
                            value = await ask(kind, text[:300])
                    elif _ALT.search(low):
                        value = email or await ask("alt", text[:300])
                    else:
                        value = await ask("alt", text[:300])
                    await _type(text_field, value.strip())
                    await _submit(page, text_field)
            except (BrowserLoginError, asyncio.CancelledError):
                raise
            except Exception as e:  # noqa: BLE001
                log.exception("tarayıcı girişi hatası")
                await _dump(page, "browser_error", f"⚠️ Tarayıcı girişinde hata: {str(e)[:200]}")
                raise BrowserLoginError(f"Tarayıcı girişinde hata: {str(e).splitlines()[0][:200]}") from e
            await _dump(page, "browser_timeout", "⏱ Zaman aşımı, son ekran:")
            raise BrowserLoginError("Tarayıcıyla giriş zaman aşımına uğradı.")
        finally:
            await browser.close()
