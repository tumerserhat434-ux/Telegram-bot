"""Telegram Mini App paneli için küçük web sunucusu (aiohttp).

Her API isteği Telegram'ın imzaladığı initData ile doğrulanır; sadece
ADMIN_IDS'teki kullanıcılar erişebilir.
"""
import asyncio
import hashlib
import hmac
import json
import logging
import time
from pathlib import Path
from urllib.parse import parse_qsl

from aiohttp import web

from .proxycheck import test_proxy
from .utils import clean_username, mask_proxy, normalize_proxy

log = logging.getLogger(__name__)
STATIC = Path(__file__).parent / "webapp"
MAX_AGE = 24 * 3600

LIMITS = {
    "hourly_limit": (1, 30),
    "work_min": (30, 720),
    "rest_min": (0, 300),
    "queue_max_min": (10, 720),
    "target_hourly_max": (1, 10),
    "scan_delay": (0, 30),
    "pass_rest_min": (0, 60),
    "notify_comments": (0, 1),
}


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


def build_app(*, db, engine, bot_token: str, admin_ids: set[int]) -> web.Application:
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
        limit = engine.setting("hourly_limit")
        workers = list(engine.workers.values())
        statuses = {w.username: engine.status(w) for w in workers}
        connected = [w for w in workers if w.ready]
        if not engine.setting("running"):
            status = "stopped"
        elif not workers:
            status = "noacc"
        elif not connected:
            status = "login"
        elif all(statuses[w.username] == "rest" for w in connected):
            status = "rest"
        else:
            status = "running"

        follow_counts = db.follow_counts()
        ig = []
        for w in workers:
            ph, left = engine.phase(w)
            row = db.ig_get(w.username)
            ig.append({
                "username": w.username,
                "active": w.active,
                "status": statuses[w.username],
                "proxy": mask_proxy(w.proxy),
                "hour": db.count_since(3600, w.username),
                "day": db.count_since(86400, w.username),
                "limit": limit,
                "follows": follow_counts.get(w.username, 0),
                "follows_synced": bool(row and row["follows_synced"]),
                "phase": ph,
                "phase_left": left,
                "next_comment": max(0, int(w.next_comment_at - now)) if w.ready else None,
                "scan_pos": w.scan_pos,
                "scan_total": w.scan_total,
                "scanning": w.scanning,
                "last_pass": int(now - w.last_pass_at) if w.last_pass_at else None,
                "slow": round(w.slow, 1),
                "error": w.last_error,
                "paused_left": max(0, int(w.paused_until - now)),
                "login_left": 0 if w.insta.logged_in else max(0, int(w.next_login_at - now)),
            })

        max_age = engine.setting("queue_max_min") * 60
        queue = [{
            "target": p["target"], "code": p["code"], "found_by": p["found_by"],
            "age": int(now - p["found_at"]), "left": max(0, int(p["found_at"] + max_age - now)),
            "working": p["media_pk"] in engine.processing,
        } for p in db.pending_posts()]

        counts = db.post_counts(86400)
        return web.json_response({
            "status": status,
            "waiting_codes": engine.waiting_codes(),
            "settings": {k: engine.setting(k) for k in LIMITS},
            "stats": {
                "hour": db.count_since(3600),
                "day": db.count_since(86400),
                "total": db.total_commented(),
                "targets": db.target_count(),
                "queue": len(queue),
                "expired_day": counts.get("expired", 0),
                "ig_ready": len(connected),
                "ig_total": len(workers),
            },
            "ig_accounts": ig,
            "queue": queue,
            "comments": [{"id": c["id"], "text": c["text"]} for c in db.comments()],
            "activity": [{
                "ig_user": r["ig_user"], "target": r["target"], "code": r["code"],
                "comment": r["comment"], "at": r["at"],
            } for r in db.recent_log(60)],
        })

    # ----- Instagram hesapları -----
    async def ig_add(request):
        body = await request.json()
        u = clean_username(str(body.get("username", "")))
        pw = str(body.get("password", ""))
        if not u:
            return bad("Geçersiz kullanıcı adı")
        if not pw:
            return bad("Şifre gerekli")
        try:
            proxy = normalize_proxy(str(body.get("proxy", "")))
        except ValueError as e:
            return bad(str(e))
        if not db.ig_add(u, pw, proxy):
            return bad("Bu hesap zaten ekli")
        engine.sync()
        return ok(username=u)

    async def ig_update(request):
        u = request.match_info["u"]
        body = await request.json()
        fields = {}
        if "active" in body:
            fields["active"] = int(bool(body["active"]))
        if "proxy" in body:
            try:
                fields["proxy"] = normalize_proxy(str(body["proxy"]))
            except ValueError as e:
                return bad(str(e))
        if body.get("password"):
            fields["password"] = str(body["password"])
        if not db.ig_update(u, **fields):
            return bad("Hesap bulunamadı")
        engine.sync()
        return ok()

    async def ig_delete(request):
        u = request.match_info["u"]
        if not db.ig_remove(u):
            return bad("Hesap bulunamadı")
        engine.sync()
        return ok()

    async def ig_login(request):
        engine.force_login(request.match_info["u"])
        return ok()

    async def ig_follows(request):
        engine.refresh_follows(request.match_info["u"])
        return ok()

    async def ig_code(request):
        c = str((await request.json()).get("code", "")).strip()
        if not c.isdigit():
            return bad("Kod sadece rakamlardan oluşmalı")
        return ok() if engine.provide_code(request.match_info["u"], c) else bad("Bu hesap şu an kod beklemiyor")

    async def proxy_test(request):
        body = await request.json()
        if "proxy" in body:
            try:
                proxy = normalize_proxy(str(body["proxy"]))
            except ValueError as e:
                return web.json_response({"ok": False, "error": str(e)})
        elif body.get("username"):
            row = db.ig_get(str(body["username"]))
            if not row:
                return bad("Hesap bulunamadı")
            proxy = row["proxy"] or ""
        else:
            proxy = ""
        res = await asyncio.to_thread(test_proxy, proxy)
        res["target"] = mask_proxy(proxy) or "sunucu IP'si"
        return web.json_response(res)

    # ----- yorumlar -----
    async def add_comments(request):
        body = await request.json()
        lines = [ln.strip() for ln in str(body.get("text", "")).splitlines() if ln.strip()]
        if not lines:
            return bad("Yorum boş olamaz")
        for ln in lines:
            db.add_comment(ln[:300])
        engine.wake()
        return ok(added=len(lines))

    async def delete_comment(request):
        return ok() if db.remove_comment(int(request.match_info["id"])) else bad("Yorum bulunamadı")

    async def clear_comments(request):
        return ok(removed=db.clear_comments())

    # ----- ayarlar & kontrol -----
    async def settings(request):
        body = await request.json()
        for key, (lo, hi) in LIMITS.items():
            if key in body:
                v = int(body[key])
                if not lo <= v <= hi:
                    return bad(f"Değer {lo}-{hi} arasında olmalı")
                db.set(key, v)
        engine.wake_all()
        return ok()

    async def control(request):
        action = (await request.json()).get("action")
        if action == "start":
            db.set("running", 1)
            engine.wake_all()
        elif action == "stop":
            db.set("running", 0)
        elif action == "login":
            engine.force_login()
        elif action == "follows":
            engine.refresh_follows()
        else:
            return bad("Bilinmeyen işlem")
        return ok()

    async def index(request):
        return web.FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})

    app = web.Application(middlewares=[auth])
    app.add_routes([
        web.get("/", index),
        web.get("/api/state", state),
        web.post("/api/ig", ig_add),
        web.post("/api/ig/{u}", ig_update),
        web.delete("/api/ig/{u}", ig_delete),
        web.post("/api/ig/{u}/login", ig_login),
        web.post("/api/ig/{u}/follows", ig_follows),
        web.post("/api/ig/{u}/code", ig_code),
        web.post("/api/proxy/test", proxy_test),
        web.post("/api/comments", add_comments),
        web.post("/api/comments/clear", clear_comments),
        web.delete("/api/comments/{id:\\d+}", delete_comment),
        web.post("/api/settings", settings),
        web.post("/api/control", control),
        web.static("/static", STATIC),
    ])
    return app


async def start_web(app: web.Application, host: str, port: int) -> web.AppRunner:
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    await web.TCPSite(runner, host, port).start()
    log.info("Mini App paneli http://%s:%s adresinde", host, port)
    return runner
