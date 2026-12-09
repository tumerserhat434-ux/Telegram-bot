"""Telegram Mini App paneli için küçük web sunucusu (aiohttp).

Her API isteği Telegram'ın imzaladığı initData ile doğrulanır; sadece ADMIN_IDS erişebilir.
"""
import hashlib
import hmac
import json
import logging
import time
from pathlib import Path
from urllib.parse import parse_qsl

from aiohttp import web

from .engine import DEFAULTS
from .proxycheck import test_proxy
from .utils import clean_username, mask_proxy, normalize_proxy

log = logging.getLogger(__name__)
STATIC = Path(__file__).parent / "webapp"
MAX_AGE = 24 * 3600

# Panelden değiştirilebilen ayarlar ve izin verilen aralıklar
SETTING_RANGES = {
    "scan_each": (0, 1), "each_gap_sec": (1, 600), "list_gap_sec": (5, 3600),
    "daily_limit": (1, 500), "delay_min": (0, 1800), "delay_max": (0, 3600),
    "min_gap_sec": (0, 3600), "max_age_min": (5, 1440), "like": (0, 1), "skip_replies": (0, 1),
    "skip_quotes": (0, 1),
}


def verify_init_data(init_data: str, bot_token: str) -> dict | None:
    try:
        data = dict(parse_qsl(init_data, strict_parsing=True))
    except ValueError:
        return None
    received = data.pop("hash", None)
    if not received:
        return None
    check = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, received):
        return None
    if time.time() - int(data.get("auth_date", 0)) > MAX_AGE:
        return None
    try:
        return json.loads(data.get("user", "{}"))
    except json.JSONDecodeError:
        return None


def build_app(*, db, engine, bot_token: str, admin_ids: set[int]) -> web.Application:
    x = engine.x

    @web.middleware
    async def auth(request, handler):
        if not request.path.startswith("/api/"):
            return await handler(request)
        user = verify_init_data(request.headers.get("X-Init-Data", ""), bot_token)
        if not user:
            return web.json_response({"error": "Telegram doğrulaması başarısız. Paneli bottan aç."}, status=401)
        if int(user.get("id", 0)) not in admin_ids:
            return web.json_response({"error": f"Yetkin yok (ID: {user.get('id')})."}, status=403)
        try:
            return await handler(request)
        except web.HTTPException:
            raise
        except Exception as e:  # noqa: BLE001
            log.exception("API hatası")
            return web.json_response({"error": str(e)}, status=500)

    def ok(**extra):
        return web.json_response({"ok": True, **extra})

    def bad(msg):
        return web.json_response({"error": msg}, status=400)

    async def body(request) -> dict:
        try:
            return await request.json()
        except Exception:  # noqa: BLE001
            return {}

    async def state(request):
        now = time.time()
        counts = db.reply_counts()
        method = db.get("x_method", "")
        return web.json_response({
            "status": engine.status(),
            "running": bool(engine.setting("running")),
            "settings": {k: engine.setting(k) for k in SETTING_RANGES},
            "account": {
                "configured": x.configured,
                "logged_in": x.logged_in,
                "me": x.me,
                "method": method,
                "user": db.get("x_user", ""),
                "email": db.get("x_email", ""),
                "error": engine.last_error,
                "pause_left": max(0, int(max(engine.paused_until, engine.scan_paused_until) - now)),
                "pause_reason": engine.pause_reason if max(engine.paused_until, engine.scan_paused_until) > now else None,
                "login_left": 0 if x.logged_in else max(0, int(engine.next_login_at - now)),
                "proxy": mask_proxy(x.proxy()),
                "list_mode": not engine.each_mode,
                "code_wait": {"kind": x.codes.kind, "prompt": x.codes.prompt} if x.codes.waiting else None,
                "has_totp": bool(db.get("x_totp")),
            },
            "stats": {
                "today": db.reply_count_since(24),
                "total": db.total_replied(),
                "last_round": int(now - engine.last_round) if engine.last_round else None,
            },
            "targets": [
                {"username": t["username"], "name": t["name"], "active": bool(t["active"]),
                 "ready": bool(t["user_id"]), "last_checked": t["last_checked"], "error": t["last_error"],
                 "replies": counts.get(t["username"], 0)}
                for t in db.targets()
            ],
            "replies": [{"id": r["id"], "text": r["text"]} for r in db.replies()],
            "activity": [
                {"tweet_id": r["tweet_id"], "target": r["target"], "text": r["text"], "status": r["status"],
                 "reply": r["reply_text"], "error": r["error"], "at": r["replied_at"] or r["found_at"]}
                for r in db.recent_tweets(40)
            ],
        })

    # ----- hedefler -----
    async def add_targets(request):
        b = await body(request)
        added, invalid, exists = [], [], []
        for raw in str(b.get("usernames", "")).replace(",", " ").split():
            u = clean_username(raw)
            if not u:
                invalid.append(raw)
            elif db.add_target(u):
                added.append(u)
            else:
                exists.append(u)
        if added:
            engine.wake()
        return ok(added=added, invalid=invalid, exists=exists)

    async def remove_target(request):
        u = clean_username(str((await body(request)).get("username", "")))
        row = db.remove_target(u) if u else None
        if not row:
            return bad("Listede yok")
        if row["in_list"]:
            await engine.remove_from_list(row["user_id"])
        return ok()

    async def toggle_target(request):
        b = await body(request)
        u = clean_username(str(b.get("username", "")))
        if not u or not db.target(u):
            return bad("Listede yok")
        db.update_target(u, active=int(bool(b.get("active"))))
        return ok()

    # ----- yanıtlar -----
    async def add_replies(request):
        lines = [ln.strip() for ln in str((await body(request)).get("text", "")).splitlines() if ln.strip()]
        too_long = [ln for ln in lines if len(ln) > 280]
        if too_long:
            return bad("Yanıt en fazla 280 karakter olabilir: " + too_long[0][:40] + "…")
        for ln in lines:
            db.add_reply(ln)
        return ok(added=len(lines))

    async def remove_reply(request):
        rid = (await body(request)).get("id")
        return ok() if isinstance(rid, int) and db.remove_reply(rid) else bad("Bulunamadı")

    # ----- ayarlar -----
    async def save_settings(request):
        b = await body(request)
        for k, v in b.items():
            if k not in SETTING_RANGES:
                continue
            lo, hi = SETTING_RANGES[k]
            try:
                v = int(v)
            except (TypeError, ValueError):
                return bad(f"{k}: sayı olmalı")
            if not lo <= v <= hi:
                return bad(f"{k}: {lo}-{hi} arası olmalı")
            db.set(k, v)
        engine.wake()
        return ok()

    async def set_running(request):
        db.set("running", int(bool((await body(request)).get("running"))))
        engine.wake()
        return ok()

    async def check_now(request):
        engine.wake()
        return ok()

    # ----- hesap -----
    async def account_cookie(request):
        b = await body(request)
        auth_token = str(b.get("auth_token", "")).strip().strip('"')
        ct0 = str(b.get("ct0", "")).strip().strip('"')
        if len(auth_token) < 20:
            return bad("auth_token eksik ya da hatalı görünüyor (40 karakter civarı olmalı).")
        x.save_cookie_login(auth_token, ct0)
        engine.force_login()
        return ok()

    async def account_password(request):
        b = await body(request)
        user = str(b.get("user", "")).strip()
        password = str(b.get("password", ""))
        if not user or not password:
            return bad("Kullanıcı adı ve şifre gerekli.")
        x.save_password_login(user, str(b.get("email", "")), password, str(b.get("totp", "")))
        engine.force_login()
        return ok()

    async def account_login(request):
        if not x.configured:
            return bad("Önce hesap bilgilerini gir.")
        if (await body(request)).get("fresh"):
            x.forget_session()
        engine.force_login()
        return ok()

    async def account_code(request):
        code = str((await body(request)).get("code", "")).strip()
        if not code:
            return bad("Kodu yaz.")
        if not x.codes.provide(code):
            return bad("Şu an kod beklenmiyor.")
        return ok()

    async def account_logout(request):
        x.logout()
        engine.force_login()
        return ok()

    async def save_proxy(request):
        try:
            p = normalize_proxy(str((await body(request)).get("proxy", "")))
        except ValueError as e:
            return bad(str(e))
        db.set("proxy", p)
        x.client = None
        if x.configured:
            x.me = None
            engine.force_login()
        return ok(proxy=mask_proxy(p))

    async def proxy_test(request):
        raw = str((await body(request)).get("proxy", "")).strip()
        try:
            p = normalize_proxy(raw) if raw else x.proxy()
        except ValueError as e:
            return bad(str(e))
        return ok(result=await test_proxy(p))

    async def index(request):
        return web.FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})

    app = web.Application(middlewares=[auth])
    app.router.add_get("/", index)
    app.router.add_get("/api/state", state)
    for path, fn in [
        ("targets", add_targets), ("targets/remove", remove_target), ("targets/toggle", toggle_target),
        ("replies", add_replies), ("replies/remove", remove_reply),
        ("settings", save_settings), ("run", set_running), ("check", check_now),
        ("account/cookie", account_cookie), ("account/password", account_password),
        ("account/login", account_login), ("account/code", account_code), ("account/logout", account_logout),
        ("proxy", save_proxy), ("proxy/test", proxy_test),
    ]:
        app.router.add_post(f"/api/{path}", fn)
    return app


async def start_web(app: web.Application, host: str, port: int) -> web.AppRunner:
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, host, port).start()
    log.info("Panel http://%s:%d", host, port)
    return runner


__all__ = ["build_app", "start_web", "DEFAULTS"]
