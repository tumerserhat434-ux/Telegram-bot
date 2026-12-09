"""Telegram Mini App paneli için küçük web sunucusu (aiohttp).

Her API isteği Telegram'ın imzaladığı initData ile doğrulanır; sadece
ADMIN_IDS'teki kullanıcılar erişebilir.
"""
import asyncio
import hashlib
import hmac
import json
import logging
import re
import shutil
import time
import uuid
from pathlib import Path
from urllib.parse import parse_qsl

from aiohttp import web

from . import media
from .proxycheck import test_proxy
from .utils import clean_username, mask_proxy, normalize_proxy

log = logging.getLogger(__name__)
STATIC = Path(__file__).parent / "webapp"
MAX_AGE = 24 * 3600
MAX_UPLOAD = 300 * 1024 * 1024  # 300 MB
UPLOAD_TIMEOUT = 900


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


def build_app(*, db, engine, bot_token: str, admin_ids: set[int], tmp_dir: Path = Path("data/tmp")) -> web.Application:
    shutil.rmtree(tmp_dir, ignore_errors=True)  # yarım kalan yüklemeleri temizle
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
        limit = engine.setting("daily_limit")
        workers = list(engine.workers.values())
        ready = [w for w in workers if w.ready]
        if not engine.setting("running"):
            status = "stopped"
        elif not workers:
            status = "noacc"
        elif not ready:
            status = "login"
        elif engine.checking or engine.processing:
            status = "checking"
        else:
            status = "running"

        # Aktivite: reels başına grupla
        groups: dict[str, dict] = {}
        for r in db.recent_log(150):
            g = groups.setdefault(r["media_pk"], {"target": r["target"], "code": r["code"], "at": r["at"], "items": []})
            g["items"].append({"ig_user": r["ig_user"], "comment": r["comment"], "at": r["at"]})
        activity = list(groups.values())[:30]
        for g in activity:
            g["items"].sort(key=lambda i: i["at"])

        return web.json_response({
            "status": status,
            "waiting_codes": engine.waiting_codes(),
            "settings": {k: engine.setting(k) for k in ("interval_min", "gap_sec", "daily_limit", "hourly_checks", "per_reel")},
            "stats": {
                "today": db.comment_count_since(24),
                "total": db.total_commented(),
                "last_round": int(now - engine.last_round) if engine.last_round else None,
                "ig_ready": len(ready),
                "ig_total": len(workers),
                "round_estimate": int(engine.round_estimate),
            },
            "ig_accounts": [
                {
                    "username": w.username,
                    "active": w.active,
                    "status": w.status(),
                    "proxy": mask_proxy(w.proxy),
                    "device": w.insta.device_name(),
                    "today": db.comment_count_since(24, w.username),
                    "limit": limit,
                    "error": w.last_error,
                    "paused_left": max(0, int(w.paused_until - now)),
                    "scan_left": max(0, int(w.scan_paused_until - now)),
                    "login_left": 0 if w.insta.logged_in else max(0, int(w.next_login_at - now)),
                    "login_elapsed": int(now - w.login_started) if w.logging_in else 0,
                }
                for w in workers
            ],
            "accounts": [
                {
                    "username": a["username"],
                    "active": bool(a["active"]),
                    "ready": a["last_pk"] is not None or a["last_checked"] is not None,
                    "last_checked": a["last_checked"],
                    "last_error": a["last_error"],
                    "comments": counts.get(a["username"], 0),
                }
                for a in db.accounts()
            ],
            "comments": [{"id": c["id"], "text": c["text"]} for c in db.comments()],
            "activity": activity,
        })

    # ----- takip listesi -----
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
            engine.wake()
        return ok(added=added, invalid=invalid, exists=exists)

    async def delete_account(request):
        return ok() if db.remove_account(request.match_info["u"]) else bad("Hesap bulunamadı")

    async def toggle_account(request):
        body = await request.json()
        return ok() if db.set_account_active(request.match_info["u"], bool(body.get("active"))) else bad("Hesap bulunamadı")

    # ----- Instagram hesap havuzu -----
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

    async def ig_new_device(request):
        u = request.match_info["u"]
        w = engine.workers.get(u)
        if not w:
            return bad("Hesap bulunamadı")
        if w.lock.locked():
            return bad("Hesap şu an bir işlem yapıyor, biraz sonra dene")
        name = engine.new_device(u)
        await engine.notify(f"📱 @{u} yeni telefona taşındı: {name}. Giriş yapılıyor…")
        return ok(device=name)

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


    # ----- hesap yönetimi: profil, paylaşım, hikaye, öne çıkanlar -----
    def worker_for(u):
        w = engine.workers.get(u)
        if not w:
            raise web.HTTPBadRequest(text=json.dumps({"error": "Hesap bulunamadı"}), content_type="application/json")
        if not w.insta.logged_in:
            raise web.HTTPBadRequest(text=json.dumps({"error": "Hesap giriş yapmamış. Önce Giriş yap."}),
                                     content_type="application/json")
        return w

    async def read_form(request, job: Path) -> tuple[dict, Path | None]:
        """multipart formu okur; dosyayı diske akıtır (belleğe almaz)."""
        fields, file = {}, None
        reader = await request.multipart()
        while True:
            part = await reader.next()
            if part is None:
                break
            if part.filename:
                ext = Path(part.filename).suffix.lower()[:6] or ".bin"
                path = job / f"{part.name}{ext}"
                size = 0
                with open(path, "wb") as f:
                    while chunk := await part.read_chunk(1 << 20):
                        size += len(chunk)
                        if size > MAX_UPLOAD:
                            raise ValueError("Dosya çok büyük (en fazla 300 MB)")
                        f.write(chunk)
                if part.name == "file":
                    file = path
                else:
                    fields[part.name] = path
            else:
                fields[part.name] = (await part.text()).strip()
        # Parça parça yüklenmiş dosyalar (büyük videolar): "file_upload" / "cover_upload" = yükleme no
        for name in ("file", "cover"):
            uid = str(fields.pop(f"{name}_upload", "") or "")
            if uid:
                src = uploaded_path(uid)
                if not src:
                    raise ValueError("Yüklenen dosya bulunamadı, tekrar seç")
                dst = job / f"{name}{src.suffix}"
                src.replace(dst)
                if name == "file":
                    file = dst
                else:
                    fields[name] = dst
        return fields, file

    # ----- parça parça yükleme: bağlantı kopsa bile sadece o parça tekrar gönderilir -----
    UPLOADS = tmp_dir / "uploads"

    def uploaded_path(uid: str) -> Path | None:
        if not re.fullmatch(r"[a-f0-9]{16}", uid):
            return None
        found = [p for p in UPLOADS.glob(f"{uid}.*") if not p.name.endswith(".part")] if UPLOADS.exists() else []
        return found[0] if found else None

    async def upload_start(request):
        body = await request.json()
        size = int(body.get("size", 0))
        if size <= 0:
            return bad("Dosya boş")
        if size > MAX_UPLOAD:
            return bad("Dosya çok büyük (en fazla 300 MB)")
        ext = Path(str(body.get("name", ""))).suffix.lower()[:6] or ".bin"
        if not re.fullmatch(r"\.[a-z0-9]{1,5}", ext):
            ext = ".bin"
        UPLOADS.mkdir(parents=True, exist_ok=True)
        now = time.time()
        for old in UPLOADS.iterdir():       # 3 saatten eski yarım yüklemeleri temizle
            if now - old.stat().st_mtime > 3 * 3600:
                old.unlink(missing_ok=True)
        uid = uuid.uuid4().hex[:16]
        (UPLOADS / f"{uid}{ext}.part").write_bytes(b"")
        (UPLOADS / f"{uid}.meta").write_text(json.dumps({"size": size, "ext": ext}))
        return ok(id=uid)

    async def upload_chunk(request):
        uid = request.match_info["id"]
        meta_f = UPLOADS / f"{uid}.meta"
        if not re.fullmatch(r"[a-f0-9]{16}", uid) or not meta_f.exists():
            return bad("Yükleme bulunamadı")
        meta = json.loads(meta_f.read_text())
        part = UPLOADS / f"{uid}{meta['ext']}.part"
        offset = int(request.query.get("offset", "0"))
        have = part.stat().st_size if part.exists() else 0
        if offset > have:
            return web.json_response({"error": "Eksik parça", "have": have}, status=409)
        data = await request.read()
        with open(part, "r+b") as f:        # aynı parça tekrar gelirse üzerine yaz (idempotent)
            f.seek(offset)
            f.write(data)
            f.truncate(offset + len(data))
        have = offset + len(data)
        if have >= meta["size"]:
            part.replace(UPLOADS / f"{uid}{meta['ext']}")
            meta_f.unlink(missing_ok=True)
            return ok(have=have, done=True)
        return ok(have=have)

    JOBS: dict[str, dict] = {}   # arka plandaki paylaşım işleri (panel durumunu buradan sorar)

    class Pending(Exception):
        def __init__(self, jid):
            super().__init__(jid)
            self.jid = jid

    async def run_job(u, label, work, job: Path):
        """Uzun işi arka planda yürütür: panel kapansa / bağlantı kopsa bile tamamlanır ve Telegram'a
        bildirilir. 15 sn içinde biterse sonucu döner; bitmezse Pending(iş no) fırlatır ve panel
        /api/jobs/<no> ile durumu sorar (uzun bekleyen bağlantı Telegram içinde kopuyordu)."""
        job.joinpath(".started").touch()
        now = time.time()
        for k in [k for k, v in JOBS.items() if now - v["t"] > 3600]:
            JOBS.pop(k, None)
        jid = uuid.uuid4().hex[:12]
        JOBS[jid] = {"state": "running", "label": label, "user": u, "t": now}

        async def runner():
            try:
                return await work()
            except Exception as e:  # noqa: BLE001
                log.warning("@%s %s hatası: %s", u, label, e)
                try:
                    await engine.notify(f"❌ @{u}: {label} başarısız — {str(e)[:300]}")
                except Exception:  # noqa: BLE001
                    pass
                raise
            finally:
                shutil.rmtree(job, ignore_errors=True)
        task = asyncio.create_task(runner())
        engine._tasks.add(task)
        task.add_done_callback(engine._tasks.discard)

        def finished(t: asyncio.Task):
            rec = JOBS.get(jid)
            if rec is None:
                return
            if t.cancelled():
                rec.update(state="error", error="İptal edildi")
            elif t.exception() is not None:
                rec.update(state="error", error=str(t.exception())[:400])
            else:
                res = t.result()
                rec.update(state="done", result=res if isinstance(res, dict) else ({"url": res} if res else {}))
        task.add_done_callback(finished)

        done, _ = await asyncio.wait({task}, timeout=15)
        if task in done:
            return task.result()
        raise Pending(jid)

    async def job_status(request):
        rec = JOBS.get(request.match_info["id"])
        if not rec:
            return bad("İş bulunamadı (sunucu yeniden başlamış olabilir). Telegram bildirimine bak.")
        return web.json_response({k: rec.get(k) for k in ("state", "result", "error", "label")})

    def cleanup(job: Path):
        if not job.joinpath(".started").exists():  # iş başladıysa kendi siler
            shutil.rmtree(job, ignore_errors=True)

    def new_job() -> Path:
        job = tmp_dir / uuid.uuid4().hex
        job.mkdir(parents=True, exist_ok=True)
        return job

    async def ig_profile(request):
        w = worker_for(request.match_info["u"])
        prof = await w.call(w.insta.profile, timeout=90)
        try:
            prof["highlights"] = await w.call(w.insta.highlights, timeout=90)
        except Exception as e:  # noqa: BLE001
            prof["highlights"] = []
            prof["highlights_error"] = str(e)[:200]
        try:
            prof["stories"] = await w.call(w.insta.stories, timeout=90)
        except Exception as e:  # noqa: BLE001
            prof["stories"] = []
            prof["stories_error"] = str(e)[:200]
        try:
            prof["media"] = await w.call(w.insta.posts, timeout=90)
        except Exception as e:  # noqa: BLE001
            prof["media"] = []
            prof["media_error"] = str(e)[:200]
        return web.json_response(prof)

    async def ig_post_delete(request):
        w = worker_for(request.match_info["u"])
        await w.call(w.insta.delete_post, request.match_info["mid"], timeout=90)
        return ok()

    async def ig_story_delete(request):
        w = worker_for(request.match_info["u"])
        await w.call(w.insta.delete_story, request.match_info["pk"], timeout=90)
        return ok()

    async def ig_highlight_delete(request):
        w = worker_for(request.match_info["u"])
        await w.call(w.insta.delete_highlight, request.match_info["pk"], timeout=90)
        return ok()

    async def ig_profile_edit(request):
        u = request.match_info["u"]
        w = worker_for(u)
        body = await request.json()
        fields = {}
        for k, lim in (("full_name", 30), ("biography", 150), ("external_url", 300)):
            if k in body:
                v = str(body[k]).strip()
                if len(v) > lim:
                    return bad(f"{k} en fazla {lim} karakter olabilir")
                fields[k] = v
        if fields.get("external_url") and not fields["external_url"].startswith(("http://", "https://")):
            fields["external_url"] = "https://" + fields["external_url"]
        new_user = None
        if str(body.get("username", "")).strip():
            raw = str(body["username"]).strip().lstrip("@")
            new_user = clean_username(raw)
            if not new_user or raw.lower() != new_user or new_user.startswith(".") or new_user.endswith(".") or ".." in new_user:
                return bad("Geçersiz kullanıcı adı: sadece harf, rakam, nokta ve alt çizgi (en fazla 30)")
            if new_user == u:
                new_user = None
            elif db.ig_get(new_user):
                return bad("Bu kullanıcı adı zaten havuzda başka bir hesapta")
        try:
            done = await w.call(w.insta.edit_profile, fields.get("full_name"), fields.get("biography"),
                                fields.get("external_url"), new_user, timeout=120)
        except RuntimeError as e:
            return bad(str(e))
        finally:
            if new_user and w.insta.username == new_user and engine.workers.get(u) is w:
                engine.rename(u, new_user)
                await engine.notify(f"✏️ Kullanıcı adı değişti: @{u} → @{new_user}")
        if not done:
            return ok(username=w.insta.username, nothing=True)
        return ok(username=w.insta.username)

    def normalize_contact(kind: str, value: str) -> str:
        value = value.strip()
        if kind == "email":
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}", value):
                raise ValueError("Geçerli bir e-posta yaz")
            return value.lower()
        digits = re.sub(r"[^\d+]", "", value)
        if digits.startswith("00"):
            digits = "+" + digits[2:]
        elif digits.startswith("0"):
            digits = "+90" + digits[1:]          # 05xx... -> +905xx...
        elif not digits.startswith("+"):
            digits = ("+90" + digits) if len(digits) == 10 else "+" + digits
        if not re.fullmatch(r"\+\d{10,15}", digits):
            raise ValueError("Geçerli bir telefon numarası yaz (ör. 05xx xxx xx xx)")
        return digits

    async def ig_contact_send(request):
        u = request.match_info["u"]
        w = worker_for(u)
        body = await request.json()
        kind = "email" if body.get("kind") == "email" else "phone"
        try:
            value = normalize_contact(kind, str(body.get("value", "")))
        except ValueError as e:
            return bad(str(e))
        try:
            res = await w.call(w.insta.contact_send, kind, value, timeout=90)
        except Exception as e:  # noqa: BLE001
            return bad(f"Kod gönderilemedi: {str(e)[:250]}")
        log.info("@%s kod gönderme cevabı (%s): %s", u, kind, res)
        # Instagram'ın cevabından işe yarar bilgiler: tekrar gönderme süresi, gerçekten gönderildi mi
        info = {}
        if isinstance(res, dict):
            pvs = res.get("phone_verification_settings") or {}
            for k in ("resend_sms_delay_sec", "max_sms_count", "robocall_count_down_time_sec"):
                if k in pvs:
                    info[k] = pvs[k]
            for k in ("title", "body", "message", "is_email_legit", "email_sent"):
                if res.get(k) not in (None, ""):
                    info[k] = res[k]
            raw = {k: v for k, v in res.items() if k != "status"}
        else:
            raw = {}
        return ok(value=value, info=info, raw=str(raw)[:400])

    async def ig_contact_confirm(request):
        u = request.match_info["u"]
        w = worker_for(u)
        body = await request.json()
        kind = "email" if body.get("kind") == "email" else "phone"
        code = re.sub(r"\D", "", str(body.get("code", "")))
        if not code:
            return bad("Gelen kodu yaz")
        try:
            value = normalize_contact(kind, str(body.get("value", "")))
        except ValueError as e:
            return bad(str(e))
        try:
            await w.call(w.insta.contact_confirm, kind, value, code, timeout=90)
        except Exception as e:  # noqa: BLE001
            return bad(f"Onaylanamadı: {str(e)[:250]}")
        await engine.notify(f"✅ @{u}: {'e-posta' if kind == 'email' else 'telefon'} onaylandı ({value})")
        return ok(value=value)

    async def ig_picture(request):
        u = request.match_info["u"]
        job = new_job()
        try:
            _, file = await read_form(request, job)
            w = worker_for(u)
            if not file:
                return bad("Fotoğraf seç")
            pic = await asyncio.to_thread(media.profile_picture, file, job / "pp.jpg")

            async def work():
                await w.call(w.insta.change_picture, pic, timeout=UPLOAD_TIMEOUT)
            try:
                await run_job(u, "profil fotoğrafı", work, job)
            except Pending as p:
                return ok(job=p.jid)
            return ok()
        finally:
            cleanup(job)

    async def ig_post(request):
        """Reels (video) ya da fotoğraf gönderisi."""
        u = request.match_info["u"]
        job = new_job()
        try:
            fields, file = await read_form(request, job)
            w = worker_for(u)
            if not file:
                return bad("Video ya da fotoğraf seç")
            caption = str(fields.get("caption", ""))[:2200]

            async def work():
                if media.is_video(file):
                    vid = job / "reel.mp4"
                    await asyncio.to_thread(media.convert_video, file, vid, story=False)
                    cover = fields.get("cover")
                    if isinstance(cover, Path):
                        thumb = await asyncio.to_thread(media.cover_image, cover, job / "cover.jpg")
                    else:
                        thumb = await asyncio.to_thread(media.video_thumbnail, vid, job / "thumb.jpg")
                    code = await w.call(w.insta.upload_reel, vid, caption, thumb, timeout=UPLOAD_TIMEOUT)
                    kind, path = "Reels", "reel"
                else:
                    img = await asyncio.to_thread(media.photo_post, file, job / "post.jpg")
                    code = await w.call(w.insta.upload_photo, img, caption, timeout=UPLOAD_TIMEOUT)
                    kind, path = "Gönderi", "p"
                url = f"https://www.instagram.com/{path}/{code}/"
                await engine.notify(f"✅ @{u}: {kind} paylaşıldı\n{url}")
                return url
            try:
                url = await run_job(u, "paylaşım", work, job)
            except Pending as p:
                return ok(job=p.jid)
            return ok(url=url)
        finally:
            cleanup(job)

    async def ig_story(request):
        u = request.match_info["u"]
        job = new_job()
        try:
            fields, file = await read_form(request, job)
            w = worker_for(u)
            if not file:
                return bad("Hikaye için fotoğraf ya da video seç")
            text = str(fields.get("text", ""))[:300]
            pos = fields.get("pos") if fields.get("pos") in ("top", "center", "bottom") else "bottom"
            style = fields.get("style") if fields.get("style") in ("dark", "light", "plain") else "dark"
            link = str(fields.get("link", "")).strip()
            if link and not link.startswith(("http://", "https://")):
                link = "https://" + link
            hl_pk = str(fields.get("highlight", "")).strip()
            hl_new = str(fields.get("highlight_new", "")).strip()

            async def work():
                if media.is_video(file):
                    vid = job / "story.mp4"
                    box = await asyncio.to_thread(media.convert_video, file, vid, story=True, text=text,
                                                  pos=pos, style=style, link=link)
                    thumb = await asyncio.to_thread(media.video_thumbnail, vid, job / "thumb.jpg")
                    res = await w.call(w.insta.upload_story, vid, video=True, thumbnail=thumb, link=link,
                                       link_box=box, highlight_pk=hl_pk, highlight_title=hl_new,
                                       timeout=UPLOAD_TIMEOUT)
                else:
                    img = job / "story.jpg"
                    box = await asyncio.to_thread(media.story_photo, file, img, text, pos, style, link)
                    res = await w.call(w.insta.upload_story, img, video=False, link=link, link_box=box,
                                       highlight_pk=hl_pk, highlight_title=hl_new, timeout=UPLOAD_TIMEOUT)
                msg = f"✅ @{u}: hikaye paylaşıldı"
                if res.get("highlight"):
                    msg += f", öne çıkanlara {res['highlight']}"
                if res.get("highlight_error"):
                    msg += f"\n⚠️ Öne çıkana eklenemedi: {res['highlight_error']}"
                await engine.notify(msg)
                return res
            try:
                res = await run_job(u, "hikaye", work, job)
            except Pending as p:
                return ok(job=p.jid)
            return ok(**res)
        finally:
            cleanup(job)

    # ----- yorumlar -----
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

    # ----- ayarlar & kontrol -----
    LIMITS = {"interval_min": (1, 1440), "gap_sec": (5, 600), "daily_limit": (1, 500), "hourly_checks": (10, 300), "per_reel": (0, 50)}

    async def settings(request):
        body = await request.json()
        for key, (lo, hi) in LIMITS.items():
            if key in body:
                v = int(body[key])
                if not lo <= v <= hi:
                    return bad(f"Değer {lo}-{hi} arasında olmalı")
                db.set(key, v)
        engine.wake()
        return ok()

    async def control(request):
        action = (await request.json()).get("action")
        if action == "start":
            db.set("running", 1)
            engine.wake()
        elif action == "stop":
            db.set("running", 0)
        elif action == "check":
            engine.wake()
        elif action == "login":
            engine.force_login()
        else:
            return bad("Bilinmeyen işlem")
        return ok()

    async def index(request):
        return web.FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})

    app = web.Application(middlewares=[auth], client_max_size=MAX_UPLOAD + 1024 * 1024)
    app.add_routes([
        web.get("/", index),
        web.get("/api/state", state),
        web.post("/api/accounts", add_accounts),
        web.delete("/api/accounts/{u}", delete_account),
        web.post("/api/accounts/{u}/active", toggle_account),
        web.post("/api/ig", ig_add),
        web.post("/api/ig/{u}", ig_update),
        web.delete("/api/ig/{u}", ig_delete),
        web.post("/api/ig/{u}/login", ig_login),
        web.post("/api/ig/{u}/code", ig_code),
        web.post("/api/ig/{u}/device", ig_new_device),
        web.post("/api/proxy/test", proxy_test),
        web.get("/api/ig/{u}/profile", ig_profile),
        web.post("/api/ig/{u}/profile", ig_profile_edit),
        web.post("/api/ig/{u}/picture", ig_picture),
        web.get("/api/jobs/{id}", job_status),
        web.post("/api/upload", upload_start),
        web.post("/api/upload/{id}", upload_chunk),
        web.post("/api/ig/{u}/contact/send", ig_contact_send),
        web.post("/api/ig/{u}/contact/confirm", ig_contact_confirm),
        web.post("/api/ig/{u}/post", ig_post),
        web.post("/api/ig/{u}/story", ig_story),
        web.delete("/api/ig/{u}/story/{pk:\\d+}", ig_story_delete),
        web.delete("/api/ig/{u}/highlight/{pk:\\d+}", ig_highlight_delete),
        web.delete("/api/ig/{u}/media/{mid:\\d+(?:_\\d+)?}", ig_post_delete),
        web.post("/api/comments", add_comments),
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
