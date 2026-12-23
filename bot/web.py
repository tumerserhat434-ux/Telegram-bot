"""Telegram Mini App paneli için küçük web sunucusu (aiohttp).

Her API isteği Telegram'ın imzaladığı initData ile doğrulanır; sadece
ADMIN_IDS'teki kullanıcılar erişebilir.
"""
import asyncio
import hashlib
import io
import hmac
import json
import logging
import os
import re
import secrets
import shutil
import tempfile
import time
from pathlib import Path
from urllib.parse import parse_qsl

from aiohttp import web

from .proxycheck import test_proxy
from .utils import clean_sessionid, clean_username, mask_proxy, normalize_proxy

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
# Reels modu hesaplarının ayrı ayarları: reel_hourly_limit, reel_work_min, ...
REEL_LIMIT_KEYS = ("hourly_limit", "work_min", "rest_min", "queue_max_min", "target_hourly_max", "scan_delay", "pass_rest_min")
LIMITS.update({"reel_" + k: LIMITS[k] for k in REEL_LIMIT_KEYS})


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


def build_app(*, db, engine, bot_token: str, admin_ids: set[int], data_dir: Path = Path("data")) -> web.Application:
    photos_dir = data_dir / "photos"

    def public_url() -> str:
        return os.getenv("WEBAPP_URL", "").strip().rstrip("/")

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

    phones_dir = data_dir / "phones"

    def phone_host_problem(backend: str = "") -> str:
        from .phone import host_problem
        return host_problem(backend)

    def phone_apk_info():
        from .phone import apk_path
        p = apk_path(phones_dir)
        return {"name": p.name, "mb": round(p.stat().st_size / 1e6, 1)} if p else None

    def phone_worker(request):
        w = engine.workers.get(request.match_info["u"])
        if w is None or not w.phone:
            raise web.HTTPBadRequest(text=json.dumps({"error": "Bu hesap telefon modunda değil"}),
                                     content_type="application/json")
        return w

    async def phone_photos(request):
        """📱 Ekran → "Telefona foto/video gönder": dosyalar telefonun galerisine girer (paylaşırken seçilir)."""
        w = phone_worker(request)
        ph = w.insta.phone
        if ph is None:
            return bad("Telefon kaydı bozuk")
        reader = await request.multipart()
        tmpdir = Path(tempfile.mkdtemp(prefix="pbup_"))
        sent, errors = [], []
        try:
            idx = 0
            while (part := await reader.next()) is not None:
                if part.name != "photo" or not part.filename:
                    continue
                idx += 1
                ext = Path(part.filename).suffix.lower()
                if ext not in ph.GALLERY_EXT:
                    errors.append(f"{part.filename}: desteklenmeyen tür")
                    continue
                f = tmpdir / f"{idx}{ext}"
                size = 0
                with f.open("wb") as fh:
                    while chunk := await part.read_chunk(1 << 20):
                        size += len(chunk)
                        if size > 300 * 1024 * 1024:
                            break
                        fh.write(chunk)
                if size > 300 * 1024 * 1024:
                    errors.append(f"{part.filename}: çok büyük (en fazla 300 MB)")
                    continue
                try:
                    await asyncio.to_thread(ph.add_to_gallery, f, idx)
                    sent.append(part.filename)
                except Exception as e:  # noqa: BLE001
                    errors.append(f"{part.filename}: {e}")
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)
        if not sent:
            return bad("Gönderilemedi: " + ("; ".join(errors)[:300] or "dosya seçilmedi"))
        return ok(count=len(sent), errors=errors)

    async def phone_screen(request):
        w = phone_worker(request)
        try:
            img = await asyncio.to_thread(w.insta.phone.screenshot_jpeg)
        except Exception as e:  # noqa: BLE001
            return bad(f"Ekran alınamadı: {e}")
        return web.Response(body=img, content_type="image/jpeg", headers={"Cache-Control": "no-store"})

    async def phone_input(request):
        w = phone_worker(request)
        body = await request.json()
        kind = body.get("type")
        ins, ph = w.insta, w.insta.phone
        ins.touch_manual(90)     # elle kullanılırken bot ekrana dokunmaz
        f = lambda k: min(1.0, max(0.0, float(body.get(k, 0))))  # noqa: E731
        try:
            if kind == "tap":
                await asyncio.to_thread(getattr(ins, "tap_at", None) or ph.tap, f("x"), f("y"))
            elif kind == "swipe":
                await asyncio.to_thread(getattr(ins, "swipe_at", None) or ph.swipe, f("x1"), f("y1"), f("x2"), f("y2"),
                                        int(body.get("ms", 300)))
            elif kind == "key":
                await asyncio.to_thread(getattr(ins, "press_key", None) or ph.key, str(body.get("key", "")))
            elif kind == "text":
                text = str(body.get("text", ""))[:500]
                if not text:
                    return bad("Metin boş")
                await asyncio.to_thread(ins.type_text, text)
            elif kind == "app":
                await asyncio.to_thread(ph.open_app)
            elif kind == "done":
                ins.manual_until = 0     # ekranla işim bitti: bot devam etsin
                engine.force_login(w.username)
            else:
                return bad("Geçersiz işlem")
        except Exception as e:  # noqa: BLE001
            return bad(str(e))
        return ok()

    async def phone_action(request):
        w = phone_worker(request)
        action = (await request.json()).get("action")
        if action == "info":
            return ok(info=await asyncio.to_thread(w.insta.info))
        if action in ("restart", "wipe") and w.lock.locked() and str(getattr(w.insta, "state", "")).startswith(("açılıyor", "Instagram kuruluyor")):
            # açılmakta olan telefonu kapatmak açılışı bozuyordu
            return bad("Telefon şu an açılıyor, birkaç dakika bekle (ekran gelince kullanabilirsin)")
        if action == "restart":
            w.insta.logged_in = False
            try:
                await w.call(w.insta.phone.stop)
            except Exception as e:  # noqa: BLE001
                return bad(str(e))
            engine.force_login(w.username)
            return ok()
        if action == "wipe":
            w.insta.logged_in = False
            w.insta._d = None
            try:
                await w.call(w.insta.phone.wipe)
            except Exception as e:  # noqa: BLE001
                return bad(str(e))
            engine.force_login(w.username)     # telefon baştan kurulur, Instagram otomatik yüklenir
            return ok()
        if action == "takesession":
            # telefonda gerçek uygulamayla açılmış oturumu al, hesabı normal (API) moda geçir
            ph = getattr(w.insta, "phone", None)
            if ph is not None and not getattr(ph, "can_root", True):
                return bad("Bu telefon Google Play'li Android emülatörü: Android uygulama verisine erişime izin vermiyor, "
                           "oturum buradan alınamaz. Oturumu alınacak hesapları 🤖 redroid telefonla ekle.")
            try:   # telefon o an yorum/giriş yapıyorsa sonsuza kadar bekleme
                await asyncio.wait_for(w.lock.acquire(), 90)
            except asyncio.TimeoutError:
                return bad("Telefon şu an meşgul (yorum ya da giriş yapıyor). 1-2 dakika sonra tekrar dene.")
            try:
                res = await asyncio.to_thread(w.insta.export_session)
            except Exception as e:  # noqa: BLE001
                return bad(str(e))
            finally:
                w.lock.release()
            sess_dir = data_dir / "sessions"
            sess_dir.mkdir(parents=True, exist_ok=True)
            try:
                (sess_dir / f"{w.username}.json").unlink(missing_ok=True)   # eski (şifreli giriş) oturumu
                (sess_dir / f"{w.username}.phonedev").write_text(json.dumps(res["device"]))
            except OSError as e:
                return bad(f"Oturum kaydedilemedi: {e}")
            db.ig_update(w.username, sessionid=res["sessionid"], phone=0)
            engine.sync()
            engine.force_login(w.username)
            return ok(user_id=res["ds_user_id"])
        if action == "setname":
            name = clean_username(str((await request.json()).get("name", "")))
            if not name:
                return bad("Geçersiz kullanıcı adı")
            err = engine.rename_phone(w.username, name)
            return bad(err) if err else ok(username=name)
        if action == "readname":
            try:
                name = await w.call(w.insta.own_username)
            except Exception as e:  # noqa: BLE001
                return bad(str(e))
            err = engine.rename_phone(w.username, name)
            return bad(err) if err else ok(username=name)
        if action in ("apps_on", "apps_off"):
            ph = w.insta.phone
            fn = getattr(ph, "enable_bloat" if action == "apps_on" else "disable_bloat", None)
            if fn is None:
                return bad("Bu telefon türünde yok (sadece emülatörde)")
            try:
                n = await asyncio.to_thread(fn)
            except Exception as e:  # noqa: BLE001
                return bad(str(e))
            return ok(count=n)
        if action in ("repair", "reset"):
            from .phone import apk_path
            w.insta.touch_manual(120)          # bot bu sırada telefona dokunmasın
            w.insta.logged_in = False
            try:
                if action == "repair":
                    await asyncio.to_thread(w.insta.phone.repair_app, apk_path(phones_dir))
                else:
                    await asyncio.to_thread(w.insta.phone.reset_app)
                await asyncio.to_thread(w.insta.phone.open_app)
            except Exception as e:  # noqa: BLE001
                return bad(str(e))
            return ok()
        return bad("Geçersiz işlem")

    async def phone_apk(request):
        reader = await request.multipart()
        part = await reader.next()
        while part is not None and part.name != "apk":
            part = await reader.next()
        if part is None or not part.filename:
            return bad("APK dosyası seçilmedi")
        ext = Path(part.filename).suffix.lower()
        if ext not in (".apk", ".apks", ".apkm", ".xapk", ".zip"):
            return bad("APK, APKS, APKM ya da XAPK dosyası seç")
        d = phones_dir / "apk"
        d.mkdir(parents=True, exist_ok=True)
        tmp = d / f"upload{ext}.part"
        size = 0
        with tmp.open("wb") as fh:
            while chunk := await part.read_chunk(1 << 20):
                size += len(chunk)
                if size > 800 * 1024 * 1024:
                    fh.close()
                    tmp.unlink(missing_ok=True)
                    return bad("Dosya çok büyük")
                fh.write(chunk)
        if size < 5 * 1024 * 1024:
            tmp.unlink(missing_ok=True)
            return bad("Dosya çok küçük, Instagram APK'sı değil gibi")
        for old in d.glob("instagram.*"):
            old.unlink(missing_ok=True)
        tmp.rename(d / f"instagram{ext}")
        for w in engine.workers.values():   # Instagram'ı kurulmamış telefonlar hemen kursun
            if w.phone and not w.insta.logged_in:
                engine.force_login(w.username)
        return ok(mb=round(size / 1e6, 1))

    def ok(**extra):
        return web.json_response({"ok": True, **extra})

    def bad(msg):
        return web.json_response({"error": msg}, status=400)

    async def state(request):
        now = time.time()
        workers = list(engine.workers.values())
        statuses = {w.username: engine.status(w) for w in workers}
        connected = [w for w in workers if w.connected]
        if not engine.setting("running"):
            status = "stopped"
        elif not workers:
            status = "noacc"
        elif not connected:
            status = "login"
        elif all(statuses[w.username] in ("rest", "idle") for w in connected):
            status = "rest"
        else:
            status = "running"

        follow_counts = db.follow_counts()
        ig = []
        for w in workers:
            ph, left = engine.phase(w)
            row = db.ig_get(w.username)
            su = db.setup_get(w.username)
            setup = None
            if su and su["status"] != "cancelled":
                fc = db.fq_counts(w.username)
                setup = {
                    "status": su["status"], "followed": fc.get("done", 0), "skipped": fc.get("skipped", 0),
                    "total": sum(fc.values()), "start_after": su["start_after"], "daily_max": su["daily_max"],
                    "follow_hours": su["follow_hours"], "today": db.fq_done_since(w.username, 86400),
                    "source": su["source"], "log": su["log"],
                    "next_follow": max(0, int(w.next_follow_at - now)) if su["status"] == "follow" else None,
                }
            ig.append({
                "username": w.username,
                "active": w.active,
                "status": statuses[w.username],
                "proxy": mask_proxy(w.proxy),
                "hour": db.count_since(3600, w.username),
                "day": db.count_since(86400, w.username),
                "limit": engine.wset(w, "hourly_limit"),
                "follows": follow_counts.get(w.username, 0),
                "follows_synced": bool(row and row["follows_synced"]),
                "phase": ph,
                "phase_left": left,
                "next_comment": max(0, int(w.next_comment_at - now)) if w.ready else None,
                "scan_pos": w.scan_pos,
                "scan_total": w.scan_total,
                "scanning": w.scanning,
                "scan_paused": max(0, int(w.scan_paused_until - now)),
                "last_pass": int(now - w.last_pass_at) if w.last_pass_at else None,
                "pass_dur": w.last_pass_dur,
                "pass_running": int(now - w.pass_started) if w.scanning and w.pass_started else 0,
                "queue_win": engine.wset(w, "queue_max_min") * 60,
                "slow": round(w.slow, 1),
                "error": w.last_error,
                "comment_error": w.comment_error,
                "paused_left": max(0, int(w.paused_until - now)),
                "login_left": 0 if w.insta.logged_in else max(0, int(w.next_login_at - now)),
                "setup": setup,
                "device": w.insta.device_name(),
                "requests": w.requests,
                "requests_more": w.requests_more,
                "scan_own": w.scan_own,
                "wa_notify": w.wa_notify,
                "reels_mode": w.reels_mode,
                "reels_any": w.reels_any,
                "role": w.role,
                "phone": w.phone,
                "phone_new": engine._phone_new(w.username) if w.phone else False,
                "phone_state": getattr(w.insta, "state", "") if w.phone else "",
                "idle_left": max(0, int(w.idle_until - now)) if w.idle else 0,
                "idle_forever": w.idle and w.idle_until >= 4102444800,
            })

        max_ages = {k: engine.kset(k, "queue_max_min") * 60 for k in ("post", "reel")}

        def _why(p):
            try:
                return engine.wait_reason(p)
            except Exception:  # noqa: BLE001
                return ""
        queue = [{
            "target": p["target"], "code": p["code"], "found_by": p["found_by"], "kind": p["kind"] or "post",
            "age": int(now - p["found_at"]),
            "left": max(0, int(p["found_at"] + max_ages[p["kind"] or "post"] - now)),
            "working": p["media_pk"] in engine.processing,
            "why": _why(p),
        } for p in db.pending_posts()]

        counts = db.post_counts(86400)
        clicks = db.click_counts()
        return web.json_response({
            "status": status,
            "waiting_codes": engine.waiting_codes(),
            "settings": {k: (engine.kset("reel", k[5:]) if k.startswith("reel_") else engine.setting(k)) for k in LIMITS},
            "scan": {"found_day": engine.event_count("found"), "late_day": engine.event_count("late"),
                     "err_hour": engine.event_count("error", 3600)},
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
            "sources": [{
                "username": r["username"], "active": bool(r["active"]), "total": r["total"],
                "kind": (r["kind"] if "kind" in r.keys() else None) or "post",
                "public": r["public"], "synced": bool(r["synced_at"]),
                "synced_ago": int(now - r["synced_at"]) if r["synced_at"] else None,
                "error": r["last_error"],
            } for r in db.sources()],
            "queue": queue,
            "public_url": public_url(),
            "phone_host": phone_host_problem(),
            "phone_apk": phone_apk_info(),
            "whatsapp": {"phone": db.get("wa_phone") or "", "key_set": bool(db.get("wa_apikey"))},
            "tg_notify": db.get("tg_notify_id") or "",
            "highlight_names": db.highlight_names(),
            "shares": [{
                "id": r["id"], "username": r["username"], "kind": r["kind"], "status": r["status"],
                "result": r["result"], "caption": r["caption"] or r["text"], "link": r["link"],
                "age": int(now - r["created_at"]),
                "stats": json.loads(r["stats"]) if r["stats"] else None,
                "stats_ago": int(now - r["stats_at"]) if r["stats_at"] else None,
                "expired": r["kind"] == "story" and r["done_at"] is not None and now - r["done_at"] > 86400,
                "tracked": bool(r["token"] and r["link"]),
                "clicks": clicks.get(r["id"], (0, 0))[0], "click_people": clicks.get(r["id"], (0, 0))[1],
                "highlight": r["highlight"] or "",
            } for r in db.shares_recent(15)],
            "comments": [{"id": c["id"], "text": c["text"]} for c in db.comments("post")],
            "reel_comments": [{"id": c["id"], "text": c["text"]} for c in db.comments("reel")],
            "activity": [{
                "ig_user": r["ig_user"], "target": r["target"], "code": r["code"],
                "comment": r["comment"], "at": r["at"],
            } for r in db.recent_log(60)],
        })

    # ----- Instagram hesapları -----
    async def ig_add(request):
        body = await request.json()
        if body.get("phone_new"):
            return await ig_add_phone(body)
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
        try:
            sessionid = clean_sessionid(str(body.get("sessionid", "")))
        except ValueError as e:
            return bad(str(e))
        if not db.ig_add(u, pw, proxy, sessionid):
            return bad("Bu hesap zaten ekli")
        engine.sync()
        return ok(username=u)

    async def ig_add_phone(body):
        """📱 Telefonla ekle: sadece proxy. Telefon açılır, Instagram'a kullanıcı ekrandan kendisi girer,
        bot kullanıcı adını telefondan okuyup hesaba verir. Bot şifreyle giriş yapmaz."""
        try:
            proxy = normalize_proxy(str(body.get("proxy", "")))
        except ValueError as e:
            return bad(str(e))
        if not proxy:
            return bad("Telefonla eklemek için proxy gerekli (sunucu IP'si asla kullanılmaz)")
        backend = "redroid" if body.get("backend") == "redroid" else ""
        problem = await asyncio.to_thread(phone_host_problem, backend)
        if problem:
            return bad(("Sunucu redroid telefonuna hazır değil: " if backend else "Sunucu telefon moduna hazır değil: ") + problem)
        slot = db.free_phone_slot()
        if not slot:
            return bad("Boş telefon yeri kalmadı")
        u = f"yeni_telefon{slot}"
        n = 1
        while db.ig_get(u) is not None:
            n += 1
            u = f"yeni_telefon{slot}_{n}"
        if not db.ig_add(u, "", proxy):
            return bad("Hesap eklenemedi")
        db.ig_update(u, phone=1, phone_slot=slot, phone_key=f"tel{slot}_{int(time.time())}", phone_new=1,
                     phone_backend=backend)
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
        if body.get("unpause"):
            if not engine.unpause(u):
                return bad("Hesap bulunamadı")
            return ok()
        if "idle_hours" in body:
            try:
                hours = int(body["idle_hours"])
            except (TypeError, ValueError):
                return bad("Geçersiz süre")
            if not -1 <= hours <= 24 * 30:
                return bad("Geçersiz süre")
            if not engine.set_idle(u, hours):
                return bad("Hesap bulunamadı")
            return ok()
        if "scan_own" in body:
            fields["scan_own"] = int(bool(body["scan_own"]))
        if "wa_notify" in body:
            fields["wa_notify"] = int(bool(body["wa_notify"]))
        if "reels_mode" in body:
            fields["reels_mode"] = int(bool(body["reels_mode"]))
        if "reels_any" in body:
            fields["reels_any"] = int(bool(body["reels_any"]))
        if "role" in body:
            if body["role"] not in ("both", "comment", "scan"):
                return bad("Geçersiz görev")
            fields["role"] = body["role"]
        if "phone" in body:
            row = db.ig_get(u)
            if row is None:
                return bad("Hesap bulunamadı")
            if body["phone"]:
                problem = phone_host_problem()
                if problem:
                    return bad("Sunucu telefon moduna hazır değil: " + problem)
                if not (fields.get("proxy", row["proxy"]) or ""):
                    return bad("Telefon modu için önce bu hesaba proxy ekle (mobil proxy önerilir)")
                fields["phone"] = 1
                if not (row["phone_key"] if "phone_key" in row.keys() else ""):
                    fields["phone_key"] = u
                if not row["phone_slot"]:
                    slot = db.free_phone_slot()
                    if not slot:
                        return bad("Boş telefon yeri kalmadı")
                    fields["phone_slot"] = slot
            else:
                fields["phone"] = 0
        if body.get("password"):
            fields["password"] = str(body["password"])
        if body.get("sessionid"):
            try:
                fields["sessionid"] = clean_sessionid(str(body["sessionid"]))
            except ValueError as e:
                return bad(str(e))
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

    # ----- kaynak profiller -----
    async def source_add(request):
        body = await request.json()
        u = clean_username(str(body.get("username", "")))
        if not u:
            return bad("Geçersiz kullanıcı adı")
        if not db.source_add(u, "reel" if body.get("kind") == "reel" else "post"):
            return bad("Bu profil zaten ekli")
        engine.wake_sources()
        return ok(username=u)

    async def source_update(request):
        u = request.match_info["u"]
        body = await request.json()
        if not db.source_get(u):
            return bad("Profil bulunamadı")
        if "active" in body:
            db.source_update(u, active=int(bool(body["active"])))
        if body.get("kind") in ("post", "reel"):
            db.source_update(u, kind=body["kind"])
        engine.wake_all()
        engine.wake_sources()
        return ok()

    async def source_refresh(request):
        engine.refresh_source(request.match_info["u"])
        return ok()

    async def source_delete(request):
        if not db.source_remove(request.match_info["u"]):
            return bad("Profil bulunamadı")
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

    # ----- hesap hazırlama -----
    def _int(v, lo, hi, name):
        try:
            v = int(v)
        except (TypeError, ValueError):
            raise ValueError(f"{name} sayı olmalı")
        if not lo <= v <= hi:
            raise ValueError(f"{name} {lo}-{hi} arasında olmalı")
        return v

    async def setup_create(request):
        form = await request.post()
        u = clean_username(str(form.get("username", "")))
        if not u or not db.ig_get(u):
            return bad("Hesap bulunamadı")
        new_username = str(form.get("new_username", "")).strip()
        if new_username:
            new_username = clean_username(new_username) or ""
            if not new_username:
                return bad("Yeni kullanıcı adı geçersiz (harf, rakam, nokta, alt çizgi)")
            if new_username != u and db.ig_get(new_username):
                return bad("Bu kullanıcı adı panelde başka hesapta kayıtlı")
        source = str(form.get("source", "")).strip()
        if source:
            source = clean_username(source) or ""
            if not source:
                return bad("Kaynak hesap geçersiz")
            if source == u:
                return bad("Kaynak hesap, hazırlanan hesapla aynı olamaz")
        full_name = str(form.get("full_name", "")).strip()[:30]
        bio = str(form.get("bio", "")).strip()[:150]
        try:
            follow_hours = _int(form.get("follow_hours", 24), 1, 240, "Takip süresi")
            daily_max = _int(form.get("daily_max", 150), 10, 1000, "Günlük takip")
            start_after = _int(form.get("start_after", 150), 0, 7500, "Yoruma başlama")
        except ValueError as e:
            return bad(str(e))

        photo_path = ""
        photo = form.get("photo")
        if photo is not None and hasattr(photo, "file"):
            data = photo.file.read()
            if data:
                try:
                    from PIL import Image
                    img = Image.open(io.BytesIO(data)).convert("RGB")
                    img.thumbnail((1080, 1080))
                    photos_dir.mkdir(parents=True, exist_ok=True)
                    path = photos_dir / f"{u}_{int(time.time())}.jpg"
                    img.save(path, "JPEG", quality=92)
                    photo_path = str(path.resolve())
                except Exception:  # noqa: BLE001
                    return bad("Fotoğraf okunamadı (JPG veya PNG yükle)")

        db.setup_save(u, photo=photo_path, full_name=full_name, new_username=new_username, bio=bio,
                      private={"1": 1, "true": 1, "on": 1, "2": 2, "public": 2}.get(str(form.get("private", "1")), 0),
                      professional=int(str(form.get("professional", "0")) == "1"
                                       and str(form.get("private", "1")) in ("2", "public")),
                      source=source,
                      follow_hours=follow_hours, daily_max=daily_max, start_after=start_after)
        engine.ensure_setups()
        return ok()

    # ----- gönderi / hikaye paylaşımı -----
    def _clean_link(link: str) -> str:
        link = link.strip()[:500]
        if not link:
            return ""
        if not link.startswith(("http://", "https://")):
            link = "https://" + link
        if " " in link or "." not in link:
            raise ValueError("Bağlantı geçersiz")
        return link

    def _story_style(form) -> dict:
        size = str(form.get("text_size", "m"))
        tpos = str(form.get("text_pos", "top"))
        lpos = str(form.get("link_pos", "bottom"))
        ok_pos = ("top", "middle", "bottom")
        return {"text_size": size if size in ("s", "m", "l") else "m",
                "text_pos": tpos if tpos in ok_pos else "top",
                "link_pos": lpos if lpos in ok_pos else "bottom"}

    def _save_share_photo(form, preview=False) -> Path:
        photo = form.get("photo")
        data = photo.file.read() if photo is not None and hasattr(photo, "file") else b""
        if not data:
            raise ValueError("Fotoğraf seç")
        try:
            from PIL import Image, ImageOps
            img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
            img.thumbnail((1080, 1920) if preview else (2160, 2160))
            photos_dir.mkdir(parents=True, exist_ok=True)
            path = photos_dir / f"{'preview' if preview else 'share'}_{int(time.time() * 1000)}.jpg"
            img.save(path, "JPEG", quality=95)
            return path
        except Exception:  # noqa: BLE001
            raise ValueError("Fotoğraf okunamadı (JPG veya PNG yükle)")

    async def share_preview(request):
        """Hikayenin paylaşılacak halini resim olarak döner (yazı ve bağlantı yerleriyle)."""
        form = await request.post()
        try:
            link = _clean_link(str(form.get("link", "")))
            src = _save_share_photo(form, preview=True)
        except ValueError as e:
            return bad(str(e))
        dst = src.with_name(src.stem + "_out.jpg")
        try:
            from .media import prepare_story
            st = _story_style(form)
            await asyncio.to_thread(prepare_story, str(src), str(dst), str(form.get("text", ""))[:200], "onizleme",
                                    link, st["text_size"], st["text_pos"], st["link_pos"])
            data = dst.read_bytes()
        finally:
            src.unlink(missing_ok=True)
            dst.unlink(missing_ok=True)
        return web.Response(body=data, content_type="image/jpeg", headers={"Cache-Control": "no-store"})

    async def share_stats(request):
        engine.refresh_stats(int(request.match_info["id"]))
        return ok()

    async def share_remove(request):
        err = await engine.unshare(int(request.match_info["id"]))
        return bad(err) if err else ok()

    async def share_create(request):
        form = await request.post()
        kind = str(form.get("kind", "story"))
        if kind not in ("post", "story"):
            return bad("Geçersiz paylaşım türü")
        users = [clean_username(x) for x in str(form.get("users", "")).split(",") if x.strip()]
        users = [u for u in dict.fromkeys(users) if u and db.ig_get(u)]
        if not users:
            return bad("En az bir hesap seç")
        caption = str(form.get("caption", "")).strip()[:2200]
        text = str(form.get("text", "")).strip()[:200]
        try:
            link = _clean_link(str(form.get("link", ""))) if kind == "story" else ""
        except ValueError as e:
            return bad(str(e))
        style = _story_style(form)
        track = kind == "story" and bool(link) and str(form.get("track", "")) in ("1", "true", "on")
        if track and not public_url():
            return bad("Bot sayımı için panel adresi (WEBAPP_URL) gerekli; önce paneli kur")
        try:
            path = _save_share_photo(form)
        except ValueError as e:
            return bad(str(e))
        for u in users:
            db.share_add(u, kind, str(path.resolve()), caption if kind == "post" else "",
                         text if kind == "story" else "", link if kind == "story" else "", **style,
                         token=secrets.token_urlsafe(6) if track else "")
        engine.wake_shares()
        return ok(count=len(users))

    async def share_highlight(request):
        body = await request.json()
        title = " ".join(str(body.get("title", "")).split())[:30]
        if not title:
            return bad("Öne çıkana bir ad ver")
        err = await engine.highlight(int(request.match_info["id"]), title)
        return bad(err) if err else ok()

    BOT_UA = re.compile(r"facebookexternalhit|facebot|meta-external|bot\b|crawler|spider|preview|curl|wget|python|"
                        r"go-http|okhttp|headless|slurp|whatsapp|telegram", re.I)

    async def link_redirect(request):
        """Bot sayımlı hikaye bağlantısı: tıklamayı say, gerçek linke gönder (giriş gerektirmez)."""
        sh = db.share_by_token(request.match_info["token"])
        if sh is None or not sh["link"].startswith(("http://", "https://")):
            raise web.HTTPNotFound()
        ua = request.headers.get("User-Agent", "")
        if request.method == "GET" and ua and not BOT_UA.search(ua):
            ip = (request.headers.get("X-Forwarded-For", "").split(",")[0].strip() or request.remote or "")
            visitor = hashlib.sha256(f"{ip}|{ua}".encode()).hexdigest()[:16]
            db.click_add(sh["id"], visitor)
        raise web.HTTPFound(sh["link"], headers={"Cache-Control": "no-store"})

    async def share_delete(request):
        if not db.share_delete(int(request.match_info["id"])):
            return bad("Bulunamadı")
        return ok()

    async def setup_retry(request):
        return ok() if engine.retry_profile(request.match_info["u"]) else bad("Hazırlık bulunamadı")

    async def setup_cancel(request):
        return ok() if engine.cancel_setup(request.match_info["u"]) else bad("Hazırlık bulunamadı")

    # ----- yorumlar -----
    async def add_comments(request):
        body = await request.json()
        lines = [ln.strip() for ln in str(body.get("text", "")).splitlines() if ln.strip()]
        if not lines:
            return bad("Yorum boş olamaz")
        pool = "reel" if body.get("pool") == "reel" else "post"
        for ln in lines:
            db.add_comment(ln[:300], pool)
        engine.wake()
        return ok(added=len(lines))

    async def delete_comment(request):
        return ok() if db.remove_comment(int(request.match_info["id"])) else bad("Yorum bulunamadı")

    async def clear_comments(request):
        body = await request.json() if request.can_read_body else {}
        return ok(removed=db.clear_comments("reel" if body.get("pool") == "reel" else "post"))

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

    async def whatsapp(request):
        """Ayarlar → WhatsApp bildirimi: numara + CallMeBot API anahtarı, isteğe bağlı test mesajı."""
        body = await request.json()
        if "phone" in body:
            raw = re.sub(r"[^\d+]", "", str(body["phone"]))
            if raw.startswith("00"):
                raw = "+" + raw[2:]
            elif raw.startswith("0"):
                raw = "+90" + raw[1:]          # 05xx… → Türkiye
            elif raw and not raw.startswith("+"):
                raw = "+" + raw
            if raw and not re.fullmatch(r"\+\d{10,15}", raw):
                return bad("Numara geçersiz (ör. +905551112233)")
            db.set("wa_phone", raw)
        if "apikey" in body and str(body["apikey"]).strip():
            key = str(body["apikey"]).strip()
            if not re.fullmatch(r"[A-Za-z0-9_-]{3,64}", key):
                return bad("API anahtarı geçersiz")
            db.set("wa_apikey", key)
        if body.get("test"):
            err = await asyncio.to_thread(engine.send_whatsapp, "✅ Bot WhatsApp bildirimi çalışıyor. Yeni reels bulununca buraya link gelecek.")
            if err:
                return bad(err)
        return ok()

    async def tg_notify(request):
        """Ayarlar → Reels bildirimi (Telegram): bildirimin gideceği başka bir Telegram hesabının ID'si."""
        body = await request.json()
        if "chat_id" in body:
            raw = str(body["chat_id"]).strip()
            if raw and not re.fullmatch(r"-?\d{5,15}", raw):
                return bad("Telegram ID'si sadece rakam olmalı (o hesap bota /start yazınca ID'sini söyler)")
            db.set("tg_notify_id", raw)
        if body.get("test"):
            err = await engine.send_telegram("✅ Reels bildirimleri bu hesaba gelecek. Yeni reels bulununca link burada.")
            if err:
                return bad(err)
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

    app = web.Application(middlewares=[auth], client_max_size=20 * 1024 * 1024)
    app.add_routes([
        web.get("/", index),
        web.get("/api/state", state),
        web.post("/api/ig", ig_add),
        web.post("/api/ig/{u}", ig_update),
        web.delete("/api/ig/{u}", ig_delete),
        web.post("/api/ig/{u}/login", ig_login),
        web.post("/api/ig/{u}/follows", ig_follows),
        web.post("/api/ig/{u}/code", ig_code),
        web.get("/api/phone/{u}/screen", phone_screen),
        web.post("/api/phone/{u}/input", phone_input),
        web.post("/api/phone/{u}/photos", phone_photos),
        web.post("/api/phone/{u}/action", phone_action),
        web.post("/api/phone_apk", phone_apk),
        web.post("/api/proxy/test", proxy_test),
        web.post("/api/sources", source_add),
        web.post("/api/sources/{u}", source_update),
        web.post("/api/sources/{u}/refresh", source_refresh),
        web.delete("/api/sources/{u}", source_delete),
        web.post("/api/setup", setup_create),
        web.post("/api/share", share_create),
        web.post("/api/share/preview", share_preview),
        web.post("/api/share/{id:\\d+}/stats", share_stats),
        web.post("/api/share/{id:\\d+}/remove", share_remove),
        web.post("/api/share/{id:\\d+}/highlight", share_highlight),
        web.get("/l/{token}", link_redirect),
        web.delete("/api/share/{id:\\d+}", share_delete),
        web.delete("/api/setup/{u}", setup_cancel),
        web.post("/api/setup/{u}/retry", setup_retry),
        web.post("/api/comments", add_comments),
        web.post("/api/comments/clear", clear_comments),
        web.delete("/api/comments/{id:\\d+}", delete_comment),
        web.post("/api/settings", settings),
        web.post("/api/whatsapp", whatsapp),
        web.post("/api/tg_notify", tg_notify),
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
