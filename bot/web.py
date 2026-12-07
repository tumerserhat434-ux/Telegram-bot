"""Telegram Mini App paneli için küçük web sunucusu (aiohttp).

Her API isteği Telegram'ın imzaladığı initData ile doğrulanır; sadece
ADMIN_IDS'teki kullanıcılar erişebilir.
"""
import hashlib
import hmac
import json
import logging
import time
from pathlib import Path
from urllib.parse import parse_qsl

from aiohttp import web

from .utils import clean_username

log = logging.getLogger(__name__)
STATIC = Path(__file__).parent / "webapp"
MAX_AGE = 24 * 3600


def verify_init_data(init_data: str, bot_token: str) -> dict | None:
    """Telegram WebApp initData imzasını doğrular, geçerliyse kullanıcıyı döner."""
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


def build_app(*, db, monitor, insta, bot_token: str, admin_ids: set[int]) -> web.Application:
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

    async def state(request):
        now = time.time()
        counts = db.comment_counts()
        paused_left = max(0, int(monitor.paused_until - now))
        login_left = max(0, int(monitor.next_login_at - now)) if not insta.logged_in else 0
        if not monitor.setting("running"):
            status = "stopped"
        elif paused_left:
            status = "limited"
        elif not insta.logged_in:
            status = "login"
        elif monitor.checking:
            status = "checking"
        else:
            status = "running"
        return web.json_response({
            "status": status,
            "paused_left": paused_left,
            "login_left": login_left,
            "waiting_code": insta.codes.waiting,
            "instagram": {"username": insta.username, "logged_in": insta.logged_in},
            "settings": {
                "interval_min": monitor.setting("interval_min"),
                "daily_limit": monitor.setting("daily_limit"),
            },
            "stats": {
                "today": db.comment_count_since(24),
                "total": db.total_commented(),
                "last_round": int(now - monitor.last_round) if monitor.last_round else None,
            },
            "accounts": [
                {
                    "username": a["username"],
                    "active": bool(a["active"]),
                    "ready": a["last_pk"] is not None,
                    "last_checked": a["last_checked"],
                    "last_error": a["last_error"],
                    "comments": counts.get(a["username"], 0),
                }
                for a in db.accounts()
            ],
            "comments": [{"id": c["id"], "text": c["text"]} for c in db.comments()],
            "recent": [
                {"username": r["username"], "code": r["code"], "comment": r["comment"], "at": r["at"]}
                for r in db.recent_commented(30)
            ],
        })

    async def add_accounts(request):
        body = await request.json()
        added, invalid, exists = [], [], []
        for raw in str(body.get("usernames", "")).replace(",", " ").split():
            u = clean_username(raw)
            if not u:
                invalid.append(raw)
            elif db.add_account(u):
                added.append(u)
            else:
                exists.append(u)
        if added:
            monitor.wake()
        return ok(added=added, invalid=invalid, exists=exists)

    async def delete_account(request):
        return ok() if db.remove_account(request.match_info["u"]) else bad("Hesap bulunamadı")

    async def toggle_account(request):
        body = await request.json()
        return ok() if db.set_account_active(request.match_info["u"], bool(body.get("active"))) else bad("Hesap bulunamadı")

    async def add_comments(request):
        body = await request.json()
        lines = [ln.strip() for ln in str(body.get("text", "")).splitlines() if ln.strip()]
        if not lines:
            return bad("Yorum boş olamaz")
        for ln in lines:
            db.add_comment(ln[:300])
        return ok(added=len(lines))

    async def delete_comment(request):
        return ok() if db.remove_comment(int(request.match_info["id"])) else bad("Yorum bulunamadı")

    async def settings(request):
        body = await request.json()
        if "interval_min" in body:
            v = int(body["interval_min"])
            if not 2 <= v <= 1440:
                return bad("Aralık 2-1440 dakika olmalı")
            db.set("interval_min", v)
            monitor.wake()
        if "daily_limit" in body:
            v = int(body["daily_limit"])
            if not 1 <= v <= 500:
                return bad("Limit 1-500 olmalı")
            db.set("daily_limit", v)
        return ok()

    async def control(request):
        action = (await request.json()).get("action")
        if action == "start":
            db.set("running", 1)
            monitor.paused_until = 0
            monitor.wake()
        elif action == "stop":
            db.set("running", 0)
        elif action == "check":
            monitor.wake()
        elif action == "login":
            monitor.force_login()
        else:
            return bad("Bilinmeyen işlem")
        return ok()

    async def code(request):
        c = str((await request.json()).get("code", "")).strip()
        if not c.isdigit():
            return bad("Kod sadece rakamlardan oluşmalı")
        return ok() if insta.codes.provide(c) else bad("Şu an kod beklenmiyor")

    async def index(request):
        return web.FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})

    app = web.Application(middlewares=[auth])
    app.add_routes([
        web.get("/", index),
        web.get("/api/state", state),
        web.post("/api/accounts", add_accounts),
        web.delete("/api/accounts/{u}", delete_account),
        web.post("/api/accounts/{u}/active", toggle_account),
        web.post("/api/comments", add_comments),
        web.delete("/api/comments/{id:\\d+}", delete_comment),
        web.post("/api/settings", settings),
        web.post("/api/control", control),
        web.post("/api/code", code),
        web.static("/static", STATIC),
    ])
    return app


async def start_web(app: web.Application, host: str, port: int) -> web.AppRunner:
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    await web.TCPSite(runner, host, port).start()
    log.info("Mini App paneli http://%s:%s adresinde", host, port)
    return runner
