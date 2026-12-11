"""Telegram Mini App paneli için web sunucusu (aiohttp).

Her API isteği Telegram'ın imzaladığı initData ile doğrulanır; sadece
ADMIN_IDS'teki kullanıcılar erişebilir.
"""
import asyncio
import hashlib
import shutil
import hmac
import json
import logging
import re
import time
import uuid
from pathlib import Path
from urllib.parse import parse_qsl

from aiohttp import web

from . import effects
from .analysis import score_from_metrics
from .insta import clean_sessionid, explain
from .media import MediaError, check_reel, ensure_mp4, make_thumb, probe
from .proxycheck import test_proxy
from . import story as story_mod
from .story import make_cover
from .utils import clean_username, local, mask_proxy, normalize_proxy

class AlreadyDone(Exception):
    def __init__(self, uid):
        self.uid = uid


IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif")
SID_RE = re.compile(r"^\d{5,}:\S{20,}$")  # tarayıcıdaki sessionid çerezi: 123456789:xxxx:..
log = logging.getLogger(__name__)
STATIC = Path(__file__).parent / "webapp"
MAX_AGE = 24 * 3600
MAX_UPLOAD = 1024 * 1024 * 1024  # 1 GB
SETTING_LIMITS = {
    "per_day_start": (1, 30), "per_day_after": (1, 30), "ramp_days": (0, 60),
    "min_gap_hours": (1, 8), "quiet_start": (0, 23), "quiet_end": (0, 23), "default_volume": (0, 100),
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


def build_app(*, db, engine, vault, media_dir: Path, bot_token: str, admin_ids: set[int]) -> web.Application:
    media_dir.mkdir(parents=True, exist_ok=True)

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
        except MediaError as e:
            return web.json_response({"error": str(e)}, status=400)
        except Exception as e:  # noqa: BLE001
            log.exception("API hatası")
            return web.json_response({"error": explain(e)}, status=500)

    def ok(**extra):
        return web.json_response({"ok": True, **extra})

    def bad(msg, status=400):
        return web.json_response({"error": msg}, status=status)

    def worker(u):
        w = engine.workers.get(u)
        if not w:
            raise web.HTTPNotFound(text=json.dumps({"error": "Hesap bulunamadı"}), content_type="application/json")
        if not w.ready:
            raise web.HTTPBadRequest(text=json.dumps({"error": "Hesap giriş yapmamış"}), content_type="application/json")
        return w

    def track_short(raw):
        if not raw:
            return None
        try:
            t = json.loads(raw) if isinstance(raw, str) else raw
        except ValueError:
            return None
        return {"id": str(t.get("audio_cluster_id")), "title": t.get("title"), "artist": t.get("display_artist"),
                "cover": t.get("cover_artwork_thumbnail_uri") or t.get("cover_artwork_uri"),
                "preview": t.get("progressive_download_url") or t.get("fast_start_progressive_download_url"),
                "explicit": t.get("is_explicit")}

    def music_fields(src: dict) -> dict:
        """Formdan/JSON'dan müzik ayarlarını okur."""
        out = {}
        mode = src.get("music_mode")
        if mode is not None:
            if mode not in ("auto", "track", "none"):
                raise MediaError("Geçersiz müzik seçimi")
            out["music_mode"] = mode
            if mode == "track":
                track = src.get("music")
                track = json.loads(track) if isinstance(track, str) else track
                if not isinstance(track, dict) or not track.get("audio_cluster_id"):
                    raise MediaError("Şarkı seçilmedi")
                out["music"] = json.dumps(track)
            else:
                out["music"] = None
        if src.get("orig_volume") not in (None, ""):
            out["orig_volume"] = max(0, min(100, int(float(src["orig_volume"]))))
        return out

    def parse_at(raw: str) -> float | None:
        """'2026-12-10T21:47' (Türkiye saati) -> zaman damgası. Boşsa None."""
        raw = (raw or "").strip()
        if not raw:
            return None
        from datetime import datetime
        from .utils import TZ
        try:
            dt = datetime.fromisoformat(raw[:16]).replace(tzinfo=TZ)
        except ValueError:
            raise ValueError("Tarih/saat anlaşılamadı")
        ts = dt.timestamp()
        if ts < time.time() - 60:
            raise ValueError("Seçtiğin saat geçmişte kaldı")
        if ts > time.time() + 60 * 86400:
            raise ValueError("En fazla 60 gün sonrası seçilebilir")
        return max(ts, time.time() + 30)

    def thumb_url(path):
        return f"/thumb/{Path(path).name}" if path else None

    def post_json(p, metrics=None):
        d = {
            "id": p["id"], "username": p["username"], "caption": p["caption"], "status": p["status"],
            "planned_at": p["planned_at"], "posted_at": p["posted_at"], "hour": p["slot_hour"],
            "explore": bool(p["explore"]), "pinned": p["slot_hour"] == -1, "code": p["code"],
            "error": p["error"], "thumb": thumb_url(p["thumb"]), "cover": thumb_url(p["cover"]),
            "music_mode": p["music_mode"] or "none", "music": track_short(p["music"]),
            "orig_volume": p["orig_volume"],
            "effect": p["effect"] or "", "effect_name": effects.EFFECTS.get(p["effect"] or "", {}).get("name"),
            "fx_ready": bool(p["processed"] and p["processed_key"] == engine.fx_key(p)),
        }
        if metrics is not None:
            latest = metrics[max(metrics)] if metrics else None
            d["metrics"] = {k: latest[k] for k in ("views", "likes", "comments", "saves", "shares", "reach")} if latest else None
            d["metrics_cp"] = max(metrics) if metrics else None
            s = score_from_metrics(metrics)
            d["score"] = round(s, 2) if s is not None else None
        return d

    # ---------- parça parça yükleme (bağlantı koparsa sadece o parça tekrar gönderilir) ----------
    def _part_path(uid: str) -> Path:
        if not re.fullmatch(r"[0-9a-f]{32}", uid or ""):
            raise MediaError("Geçersiz yükleme")
        return media_dir / f"{uid}.part"

    async def chunk_start(request):
        body = await request.json()
        size = int(body.get("size") or 0)
        if size <= 0 or size > MAX_UPLOAD:
            return bad("Dosya en fazla 1 GB olabilir")
        need = size + 300 * 1024 * 1024
        if shutil.disk_usage(media_dir).free < need:
            await engine.cleanup_media()
            free = shutil.disk_usage(media_dir).free
            if free < need:
                return bad(f"Sunucuda yer kalmadı (boş: {free // 1048576} MB). Eski videoları sil ya da sunucuda yer aç.")
        uid = uuid.uuid4().hex
        _part_path(uid).touch()
        return ok(id=uid)

    async def chunk_put(request):
        p = _part_path(request.match_info["uid"])
        if not p.exists():
            return bad("Yükleme bulunamadı, baştan dene")
        offset = int(request.query.get("offset", "0"))
        data = await request.read()
        have = p.stat().st_size
        if offset > have:
            return bad(f"Eksik parça (sunucuda {have})")
        with p.open("r+b") as f:  # aynı parça iki kez gelirse üstüne yazılır, çift eklenmez
            f.seek(offset)
            f.write(data)
            f.truncate(offset + len(data))
        return ok(size=offset + len(data))

    done_uploads: dict[str, dict] = {}  # aynı yükleme tekrar gelirse (cevap yolda kaybolduysa) aynı sonucu ver

    def _take_part(uid: str, name: str, allowed) -> Path:
        p = _part_path(uid)
        if uid in done_uploads:
            raise AlreadyDone(uid)
        if not p.exists():
            raise MediaError("Yüklenen dosya bulunamadı, tekrar dene")
        ext = Path(name or "").suffix.lower() or ".bin"
        if ext not in allowed:
            p.unlink(missing_ok=True)
            raise MediaError(f"Desteklenmeyen dosya türü: {ext}")
        dst = media_dir / f"{uid}{ext}"
        p.replace(dst)
        return dst

    async def save_upload(request, allowed: tuple[str, ...]) -> tuple[dict, Path | None]:
        """multipart formu okur, dosyayı diske akıtır (ya da önceden parça parça yüklenmiş dosyayı alır)."""
        fields, path = await _read_form(request, allowed)
        if not path and fields.get("file_upload"):
            fields["_uid"] = fields["file_upload"]
            path = _take_part(fields.pop("file_upload"), fields.pop("file_name", ""), allowed)
        if not fields.get("_cover") and fields.get("cover_upload"):
            fields["_cover"] = str(_take_part(fields.pop("cover_upload"), fields.pop("cover_name", ""), IMAGE_EXT))
        return fields, path

    async def _read_form(request, allowed):
        fields, path = {}, None
        if not request.content_type.startswith("multipart/"):
            return {k: str(v).strip() for k, v in (await request.post()).items()}, None
        free = shutil.disk_usage(media_dir).free
        need = (request.content_length or 0) + 300 * 1024 * 1024
        if free < need:
            await engine.cleanup_media()
            free = shutil.disk_usage(media_dir).free
            if free < need:
                raise MediaError(f"Sunucuda yer kalmadı (boş: {free // 1048576} MB). Sıradaki eski videoları sil "
                                 "ya da sunucuda yer aç.")
        # Hata olsa bile formun tamamı okunur, sonra hata verilir: yarıda cevap verilirse telefon
        # bunu "Bağlantı hatası" olarak gösteriyor ve gerçek sebep görünmüyordu.
        reader = await request.multipart()
        error = None
        async for part in reader:
            if part.filename and part.name in ("cover", "file"):
                ext = Path(part.filename).suffix.lower() or ".bin"
                ok_types = IMAGE_EXT if part.name == "cover" else allowed
                if error or ext not in ok_types:
                    error = error or (f"Kapak için fotoğraf seç ({ext} olmaz)" if part.name == "cover"
                                      else f"Desteklenmeyen dosya türü: {ext}")
                    while await part.read_chunk(1 << 20):
                        pass
                    continue
                dst = media_dir / f"{uuid.uuid4().hex}{ext}"
                with dst.open("wb") as f:
                    while chunk := await part.read_chunk(1 << 20):
                        f.write(chunk)
                if part.name == "cover":
                    fields["_cover"] = str(dst)
                else:
                    path = dst
            elif part.filename:
                while await part.read_chunk(1 << 20):
                    pass
            else:
                fields[part.name] = (await part.text()).strip()
        if error:
            for f in (path, fields.get("_cover")):
                if f:
                    Path(f).unlink(missing_ok=True)
            raise MediaError(error)
        return fields, path

    # ---------- durum ----------
    async def state(request):
        now = time.time()
        accounts = []
        for a in db.accounts():
            u = a["username"]
            w = engine.workers.get(u)
            queue = [p for p in db.queue(u)]
            nxt = min((p["planned_at"] for p in queue if p["status"] == "queued" and p["planned_at"]), default=None)
            today_start = local(now).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
            accounts.append({
                "username": u,
                "active": bool(a["active"]),
                "status": w.status() if w else "wait",
                "error": w.last_error if w else "",
                "blocked": w.blocked if w else False,
                "login_left": max(0, int(w.next_login_at - now)) if w and not w.ready else 0,
                "info": json.loads(a["info"] or "{}"),
                "start_at": a["start_at"],
                "queued": sum(1 for p in queue if p["status"] == "queued"),
                "failed": sum(1 for p in queue if p["status"] == "failed"),
                "next_at": nxt,
                "today": len(db.posted_since(u, today_start)),
                "per_day": engine.per_day(u, local(now).date()),
                "posted_total": len(db.posted(u, 10000)),
                "has_password": bool(vault.dec(a["password"])), "has_sessionid": bool(a["sessionid"]),
            })
        all_metrics = db.all_metrics()
        return web.json_response({
            "now": now,
            "running": bool(db.get("running")),
            "busy": engine.busy,
            "waiting_codes": engine.waiting_codes(),
            "proxy": mask_proxy(db.get("proxy")),
            "settings": {**{k: db.get(k) for k in SETTING_LIMITS},
                         **{k: db.get(k) for k in ("default_music", "default_effect", "wm_on", "wm_pos")}},
            "accounts": accounts,
            "queue": [dict(post_json(p), late=engine.why_late(p) if p["status"] == "queued" and p["planned_at"]
                           and p["planned_at"] < now - 60 else None) for p in db.queue()],
            "posted": [post_json(p, all_metrics.get(p["id"], {})) for p in db.posted(limit=60)],
            "stories": [story_json(st) for st in db.stories(limit=60)],
        })

    async def analysis(request):
        u = request.query.get("u") or None
        if engine.model is None:
            await asyncio.to_thread(engine.rebuild_model)
        rep = engine.model.report(u)
        all_metrics = db.all_metrics()
        rows = [post_json(p, all_metrics.get(p["id"], {})) for p in db.posted(u, 300)]
        # saat bazında gerçek ortalamalar (izlenme)
        by_hour: dict[int, list] = {}
        for r in rows:
            if r["metrics"] and r["posted_at"]:
                by_hour.setdefault(local(r["posted_at"] + 25 * 60).hour, []).append(r["metrics"]["views"] or 0)
        rep["real"] = {h: {"n": len(v), "avg_views": round(sum(v) / len(v))} for h, v in by_hour.items()}
        rep["posts"] = rows
        return web.json_response(rep)

    # ---------- hesaplar ----------
    async def acc_add(request):
        body = await request.json()
        u = clean_username(str(body.get("username", "")))
        pw = str(body.get("password", ""))
        sid = clean_sessionid(str(body.get("sessionid", "")))
        if not u:
            return bad("Geçersiz kullanıcı adı")
        if not pw and not sid:
            return bad("Şifre ya da sessionid gerekli")
        if sid and not SID_RE.match(sid):
            return bad("Sessionid hatalı görünüyor: rakamla başlayan uzun değeri tam kopyala")
        start_h = max(0, min(24 * 14, float(body.get("start_hours") or 0)))
        if not db.add_account(u, vault.enc(pw), time.time() + start_h * 3600, vault.enc(sid) if sid else None):
            return bad("Bu hesap zaten ekli")
        engine.sync()
        return ok(username=u)

    async def acc_update(request):
        u = request.match_info["u"]
        body = await request.json()
        fields = {}
        if "active" in body:
            fields["active"] = int(bool(body["active"]))
        if body.get("password"):
            fields["password"] = vault.enc(str(body["password"]))
        if body.get("sessionid"):
            sid = clean_sessionid(str(body["sessionid"]))
            if not SID_RE.match(sid):
                return bad("Sessionid hatalı görünüyor: rakamla başlayan uzun değeri tam kopyala")
            fields["sessionid"] = vault.enc(sid)
        if "start_hours" in body:
            fields["start_at"] = time.time() + max(0, float(body["start_hours"] or 0)) * 3600
        if not db.update_account(u, **fields):
            return bad("Hesap bulunamadı")
        if "password" in fields or "sessionid" in fields:
            engine.reload_password(u)
        engine.wake()
        return ok()

    async def acc_delete(request):
        u = request.match_info["u"]
        if not db.remove_account(u):
            return bad("Hesap bulunamadı")
        (engine.sessions / f"{u}.json").unlink(missing_ok=True)
        engine.sync()
        return ok()

    async def acc_login(request):
        u = request.match_info["u"]
        if u not in engine.workers:
            return bad("Hesap bulunamadı")
        asyncio.create_task(engine.login(u, force=True))
        return ok()

    async def acc_code(request):
        c = str((await request.json()).get("code", "")).strip()
        if not c.isdigit():
            return bad("Kod sadece rakamlardan oluşmalı")
        return ok() if engine.provide_code(request.match_info["u"], c) else bad("Bu hesap şu an kod beklemiyor")

    async def acc_refresh(request):
        u = request.match_info["u"]
        worker(u)
        info = await engine.refresh_profile(u)
        return ok(info=info)

    async def acc_profile(request):
        u = request.match_info["u"]
        w = worker(u)
        body = await request.json()
        args = {k: str(body[k]).strip() for k in ("full_name", "biography", "external_url") if k in body}
        if len(args.get("biography", "")) > 150:
            return bad("Biyografi en fazla 150 karakter olabilir")
        await engine.ig(f"@{u} profil düzenleniyor", w.insta.edit_profile, **args)
        await engine.refresh_profile(u, quiet=True)
        return ok()

    async def acc_avatar(request):
        u = request.match_info["u"]
        w = worker(u)
        _, path = await save_upload(request, IMAGE_EXT)
        if not path:
            return bad("Fotoğraf seçilmedi")
        try:
            if path.suffix != ".jpg":
                jpg = path.with_suffix(".jpg")
                await asyncio.to_thread(_to_jpg, path, jpg)
                path.unlink(missing_ok=True)
                path = jpg
            await engine.ig(f"@{u} profil resmi değiştiriyor", w.insta.change_picture, path)
        finally:
            path.unlink(missing_ok=True)
        await engine.refresh_profile(u, quiet=True)
        return ok()

    async def acc_pro(request):
        u = request.match_info["u"]
        w = worker(u)
        kind = (await request.json()).get("kind", "creator")
        if kind not in ("creator", "business"):
            return bad("Geçersiz hesap türü")
        await engine.ig(f"@{u} profesyonel hesaba geçiyor", w.insta.make_professional, kind)
        await engine.refresh_profile(u, quiet=True)
        return ok()

    async def acc_public(request):
        u = request.match_info["u"]
        w = worker(u)
        await engine.ig(f"@{u} herkese açık yapılıyor", w.insta.set_public)
        await engine.refresh_profile(u, quiet=True)
        return ok()

    async def acc_private(request):
        u = request.match_info["u"]
        w = worker(u)
        await engine.ig(f"@{u} gizli hesap yapılıyor", w.insta.set_private)
        await engine.refresh_profile(u, quiet=True)
        return ok()

    # ---------- hikayeler ----------
    def story_json(st):
        try:
            viewers = json.loads(st["viewers"] or "[]")
        except ValueError:
            viewers = []
        return {"id": st["id"], "username": st["username"], "kind": st["kind"], "link": st["link"],
                "posted_at": st["posted_at"], "views": st["views"], "likes": st["likes"], "viewers": viewers,
                "checked_at": st["checked_at"], "final": bool(st["final"]), "thumb": thumb_url(st["thumb"]),
                "link_ok": None if st["link_ok"] is None else bool(st["link_ok"])}

    async def story_delete(request):
        sid = int(request.match_info["id"])
        if not db.story(sid):
            return bad("Hikaye bulunamadı")
        await engine.delete_story(sid)
        return ok()

    async def story_refresh(request):
        sid = int(request.match_info["id"])
        if not db.story(sid):
            return bad("Hikaye bulunamadı")
        await engine.refresh_story(sid)
        return ok(story=story_json(db.story(sid)))

    async def acc_story(request):
        u = request.match_info["u"]
        worker(u)
        fields, path = await save_upload(request, IMAGE_EXT + (".mp4", ".mov", ".m4v"))
        if not path:
            return bad("Dosya seçilmedi")
        link = (fields.get("link") or "").strip()
        if link and not re.match(r"^https?://[^\s]+\.[^\s]+", link):
            if re.match(r"^[^\s]+\.[^\s]+$", link):
                fields["link"] = "https://" + link
            else:
                path.unlink(missing_ok=True)
                return bad("Bağlantı geçersiz. Örnek: https://site.com")
        text = (fields.get("text") or "").strip()[:300]
        tpos = fields.get("text_pos") if fields.get("text_pos") in story_mod.TEXT_Y else "bottom"
        tstyle = fields.get("text_style") if fields.get("text_style") in story_mod.STYLES else "dark"
        lpos = fields.get("link_pos") if fields.get("link_pos") in story_mod.LINK_Y else "bottom"
        ly = story_mod.link_y(lpos, tpos, bool(text))
        link = (fields.get("link") or "").strip()
        label = story_mod.link_label(link, (fields.get("link_text") or "").strip()[:40]) if link else ""
        box = (0.5, 0.06)
        thumb = None
        try:
            if path.suffix in (".mp4", ".mov", ".m4v"):
                path = await asyncio.to_thread(ensure_mp4, path)
                if text or label:
                    out = path.with_name(path.stem + ".story.mp4")
                    box = await asyncio.to_thread(story_mod.compose_video, path, out, text, tpos, tstyle, label, ly)
                    path.unlink(missing_ok=True)
                    path = out
                thumb = await asyncio.to_thread(make_thumb, path, 0.5)
                kind = "video"
            else:
                out = path.with_name(path.stem + ".story.jpg")
                box = await asyncio.to_thread(story_mod.compose_photo, path, out, text, tpos, tstyle, label, ly)
                path.unlink(missing_ok=True)
                path = out
                kind = "photo"
        except Exception:
            path.unlink(missing_ok=True)
            raise
        keep = media_dir / f"{uuid.uuid4().hex}.jpg"
        try:
            await asyncio.to_thread(_small_jpg, thumb or path, keep)
        except Exception:  # noqa: BLE001
            keep = None
        sid = await engine.post_story(u, path, kind, thumb, link, keep, link_y=ly, link_box=box)
        return ok(id=sid)

    # ---------- videolar ----------
    async def post_add(request):
        try:
            fields, path = await save_upload(request, (".mp4", ".mov", ".m4v", ".webm", ".mkv"))
        except AlreadyDone as d:
            return ok(**done_uploads[d.uid])
        uid = fields.get("_uid")
        u = clean_username(fields.get("username", ""))
        try:
            manual_at = parse_at(fields.get("at", ""))
        except ValueError as e:
            if path:
                path.unlink(missing_ok=True)
            return bad(str(e))
        raw_cover = Path(fields.pop("_cover")) if fields.get("_cover") else None
        if not path:
            if raw_cover:
                raw_cover.unlink(missing_ok=True)
            return bad("Video seçilmedi")
        if not u or not db.account(u):
            path.unlink(missing_ok=True)
            if raw_cover:
                raw_cover.unlink(missing_ok=True)
            return bad("Hesap seç")
        try:
            path = await asyncio.to_thread(ensure_mp4, path)
            info = await asyncio.to_thread(probe, path)
            cover = float(fields.get("cover_sec") or 1.0)
            thumb = await asyncio.to_thread(make_thumb, path, min(cover, max(info["duration"] - 0.2, 0)))
        except Exception:
            path.unlink(missing_ok=True)
            raise
        caption = fields.get("caption", "")[:2200]
        try:
            mf = music_fields(fields)
        except Exception:
            for f in (path, thumb):
                Path(f).unlink(missing_ok=True)
            raise
        eff = fields.get("effect", db.get("default_effect")) or ""
        if eff and eff not in effects.EFFECTS:
            eff = ""
        pid = db.add_post(u, str(path), str(thumb), caption,
                          music_mode=mf.get("music_mode", db.get("default_music")), music=mf.get("music"),
                          orig_volume=mf.get("orig_volume", db.get("default_volume")), effect=eff)
        if manual_at:
            db.update_post(pid, planned_at=manual_at, slot_hour=-1, explore=0)
        if raw_cover:
            try:
                db.update_post(pid, cover=str(await asyncio.to_thread(_cover_from, raw_cover, info)))
            except Exception as e:  # noqa: BLE001
                log.warning("kapak hazırlanamadı: %s", e)
            finally:
                raw_cover.unlink(missing_ok=True)
        await asyncio.to_thread(engine.plan)
        p = db.post(pid)
        res = dict(id=pid, planned_at=p["planned_at"], warnings=check_reel(info))
        if uid:
            done_uploads[uid] = res
        return ok(**res)

    async def post_update(request):
        pid = int(request.match_info["id"])
        p = db.post(pid)
        if not p:
            return bad("Video bulunamadı")
        body = await request.json()
        action = body.get("action")
        if "caption" in body:
            db.update_post(pid, caption=str(body["caption"])[:2200])
        if "effect" in body:
            eff = str(body["effect"] or "")
            if eff and eff not in effects.EFFECTS:
                return bad("Bilinmeyen efekt")
            db.update_post(pid, effect=eff)
        mf = music_fields(body)
        if mf:
            if p["status"] == "posted":
                return bad("Paylaşılmış videonun müziği değişmez")
            db.update_post(pid, **mf)
        if action == "top":
            db.move_to_top(pid)
            db.update_post(pid, slot_hour=None, planned_at=None)
        elif action == "now":
            if p["status"] == "posted":
                return bad("Bu video zaten paylaşıldı")
            db.update_post(pid, status="queued", planned_at=time.time(), slot_hour=-1, tries=0)
        elif action == "retry":
            db.update_post(pid, status="queued", planned_at=None, slot_hour=None, tries=0, error=None)
        elif action == "auto":
            db.update_post(pid, slot_hour=None, planned_at=None)
        elif action == "time":
            if p["status"] == "posted":
                return bad("Bu video zaten paylaşıldı")
            try:
                at = parse_at(str(body.get("at", "")))
            except ValueError as e:
                return bad(str(e))
            if not at:
                return bad("Tarih ve saat seç")
            db.update_post(pid, status="queued", planned_at=at, slot_hour=-1, explore=0, tries=0)
        engine.wake()
        return ok()

    def _cover_from(src: Path, info: dict) -> Path:
        ratio = (info.get("width") or 9) / (info.get("height") or 16)
        return make_cover(src, media_dir / f"{uuid.uuid4().hex}.jpg", ratio)

    async def post_cover(request):
        """Kapak: fotoğraf yükle, videodan kare seç (cover_sec) ya da kaldır (remove=1)."""
        pid = int(request.match_info["id"])
        p = db.post(pid)
        if not p:
            return bad("Video bulunamadı")
        if p["status"] in ("posted", "posting"):
            return bad("Paylaşılmış videonun kapağı değişmez")
        fields, path = await save_upload(request, IMAGE_EXT)
        raw = Path(fields.pop("_cover")) if fields.get("_cover") else path
        old_cover = p["cover"]
        try:
            if raw:
                info = await asyncio.to_thread(probe, Path(p["video"]))
                db.update_post(pid, cover=str(await asyncio.to_thread(_cover_from, raw, info)))
            elif fields.get("cover_sec"):
                info = await asyncio.to_thread(probe, Path(p["video"]))
                sec = min(max(0.0, float(fields["cover_sec"])), max(info["duration"] - 0.2, 0))
                await asyncio.to_thread(make_thumb, Path(p["video"]), sec)  # p["thumb"] dosyasının üstüne yazar
                db.update_post(pid, cover=None)
            elif fields.get("remove"):
                db.update_post(pid, cover=None)
            else:
                return bad("Kapak için fotoğraf ya da saniye seç")
        finally:
            if raw:
                raw.unlink(missing_ok=True)
        if old_cover and old_cover != db.post(pid)["cover"]:
            Path(old_cover).unlink(missing_ok=True)
        return ok(cover=thumb_url(db.post(pid)["cover"]), thumb=thumb_url(p["thumb"]) + f"?v={int(time.time())}")

    async def acc_username(request):
        u = request.match_info["u"]
        worker(u)
        body = await request.json()
        new = clean_username(str(body.get("username", "")))
        if not new or not re.fullmatch(r"[a-z0-9._]{1,30}", new) or new.startswith(".") or new.endswith(".") or ".." in new:
            return bad("Geçersiz kullanıcı adı: harf, rakam, nokta ve alt çizgi (en fazla 30)")
        if new == u:
            return bad("Bu zaten şu anki kullanıcı adı")
        await engine.rename_account(u, new)
        return ok(username=new)

    async def post_delete(request):
        pid = int(request.match_info["id"])
        p = db.post(pid)
        if not p:
            return bad("Video bulunamadı")
        if p["status"] == "posting":
            return bad("Şu an paylaşılıyor, bekle")
        if p["status"] != "posted":
            for f in (p["video"], p["thumb"], p["processed"], p["cover"]):
                if f:
                    Path(f).unlink(missing_ok=True)
        db.delete_post(pid)
        engine.wake()
        return ok()

    # ---------- ayarlar ----------
    async def settings(request):
        body = await request.json()
        for key, (lo, hi) in SETTING_LIMITS.items():
            if key in body:
                v = int(body[key])
                if not lo <= v <= hi:
                    return bad(f"Değer {lo}-{hi} arasında olmalı")
                db.set(key, v)
        engine.wake()
        return ok()

    async def proxy_save(request):
        try:
            p = normalize_proxy(str((await request.json()).get("proxy", "")))
        except ValueError as e:
            return bad(str(e))
        db.set("proxy", p)
        engine.apply_proxy()
        return ok(proxy=mask_proxy(p))

    async def proxy_test(request):
        body = await request.json()
        try:
            p = normalize_proxy(str(body["proxy"])) if body.get("proxy") else (db.get("proxy") or "")
        except ValueError as e:
            return web.json_response({"ok": False, "error": str(e)})
        res = await asyncio.to_thread(test_proxy, p)
        res["target"] = mask_proxy(p) or "sunucu IP'si"
        return web.json_response(res)

    # ---------- müzik ----------
    async def music_trending(request):
        tracks = await engine.trending(request.query.get("u") or None, force=request.query.get("force") == "1")
        if not tracks and not any(w.ready for w in engine.workers.values()):
            return bad("Trend müzikleri görmek için en az bir hesabın giriş yapmış olması lazım")
        return web.json_response({"tracks": [{**track_short(t), "raw": t} for t in tracks[:40]]})

    async def music_search(request):
        q = request.query.get("q", "").strip()
        if len(q) < 2:
            return bad("Aramak için en az 2 harf yaz")
        u = request.query.get("u")
        w = engine.workers.get(u) if u else None
        if not w or not w.ready:
            w = next((x for x in engine.workers.values() if x.ready), None)
        if not w:
            return bad("Arama için en az bir hesabın giriş yapmış olması lazım")
        tracks = await engine.ig("müzik aranıyor", w.insta.search_tracks, q)
        return web.json_response({"tracks": [{**track_short(t), "raw": t} for t in tracks[:30]]})

    async def music_default(request):
        body = await request.json()
        if body.get("default_music") in ("auto", "none"):
            db.set("default_music", body["default_music"])
        return ok()

    # ---------- efekt & filigran ----------
    async def fx_list(request):
        return web.json_response({"effects": effects.catalog(), "positions": effects.WM_POSITIONS})

    async def fx_settings(request):
        body = await request.json()
        if "wm_on" in body:
            db.set("wm_on", int(bool(body["wm_on"])))
        if body.get("wm_pos") in effects.WM_POSITIONS:
            db.set("wm_pos", body["wm_pos"])
        if "default_effect" in body:
            eff = str(body["default_effect"] or "")
            if eff and eff not in effects.EFFECTS:
                return bad("Bilinmeyen efekt")
            db.set("default_effect", eff)
        return ok()

    fx_dir = media_dir / "fxcache"

    def sample_image() -> Path:
        """Önizleme için örnek kare: en son eklenen videonun kapağı, yoksa renkli bir örnek."""
        thumbs = sorted(media_dir.glob("*.jpg"), key=lambda f: f.stat().st_mtime, reverse=True)
        thumbs = [t for t in thumbs if re.fullmatch(r"[0-9a-f]{32}\.jpg", t.name)]
        if thumbs:
            return thumbs[0]
        sample = media_dir / "sample.jpg"
        if not sample.exists():
            import subprocess
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                            "gradients=s=540x960:c0=0xff6b6b:c1=0x4ecdc4:c2=0xffe66d:c3=0x5f27cd:nb_colors=4",
                            "-frames:v", "1", str(sample)], check=True, timeout=60)
        return sample

    async def fx_preview(request):
        src, eff = request.match_info["src"], request.match_info["eff"]
        eff = "" if eff == "none" else eff
        if eff and eff not in effects.EFFECTS:
            raise web.HTTPNotFound()
        if src == "sample":
            img = await asyncio.to_thread(sample_image)
        elif re.fullmatch(r"[0-9a-f]{32}", src) and (media_dir / f"{src}.jpg").exists():
            img = media_dir / f"{src}.jpg"
        else:
            raise web.HTTPNotFound()
        u = clean_username(request.query.get("u", "")) or ""
        wm = f"@{u}" if u and request.query.get("wm") == "1" else ""
        pos = request.query.get("pos") if request.query.get("pos") in effects.WM_POSITIONS else "right"
        fx_dir.mkdir(exist_ok=True)
        out = fx_dir / f"{img.stem}_{eff or 'none'}_{u if wm else ''}_{pos if wm else ''}.jpg"
        if not out.exists() or out.stat().st_mtime < img.stat().st_mtime:
            try:
                await asyncio.to_thread(effects.preview, img, out, eff, wm, "right" if pos == "move" else pos)
            except MediaError:
                raise web.HTTPInternalServerError()
        return web.FileResponse(out, headers={"Cache-Control": "max-age=3600"})

    async def control(request):
        action = (await request.json()).get("action")
        if action in ("start", "stop"):
            db.set("running", int(action == "start"))
            engine.wake()
            return ok()
        return bad("Bilinmeyen işlem")

    async def index(request):
        return web.FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})

    async def thumb(request):
        name = request.match_info["name"]
        if not re.fullmatch(r"[0-9a-f]{32}\.jpg", name) or not (media_dir / name).exists():
            raise web.HTTPNotFound()
        return web.FileResponse(media_dir / name, headers={"Cache-Control": "max-age=86400"})

    app = web.Application(middlewares=[auth], client_max_size=MAX_UPLOAD)
    app.add_routes([
        web.get("/", index),
        web.get("/thumb/{name}", thumb),
        web.get("/fx/{src}/{eff}.jpg", fx_preview),
        web.get("/api/state", state),
        web.get("/api/analysis", analysis),
        web.post("/api/accounts", acc_add),
        web.post("/api/accounts/{u}", acc_update),
        web.delete("/api/accounts/{u}", acc_delete),
        web.post("/api/accounts/{u}/login", acc_login),
        web.post("/api/accounts/{u}/code", acc_code),
        web.post("/api/accounts/{u}/refresh", acc_refresh),
        web.post("/api/accounts/{u}/profile", acc_profile),
        web.post("/api/accounts/{u}/username", acc_username),
        web.post("/api/posts/{id:\\d+}/cover", post_cover),
        web.post("/api/upload", chunk_start),
        web.put("/api/upload/{uid}", chunk_put),
        web.post("/api/accounts/{u}/avatar", acc_avatar),
        web.post("/api/accounts/{u}/pro", acc_pro),
        web.post("/api/accounts/{u}/public", acc_public),
        web.post("/api/accounts/{u}/private", acc_private),
        web.post("/api/stories/{id:\\d+}/refresh", story_refresh),
        web.delete("/api/stories/{id:\\d+}", story_delete),
        web.post("/api/accounts/{u}/story", acc_story),
        web.post("/api/posts", post_add),
        web.post("/api/posts/{id:\\d+}", post_update),
        web.delete("/api/posts/{id:\\d+}", post_delete),
        web.post("/api/settings", settings),
        web.post("/api/proxy", proxy_save),
        web.post("/api/proxy/test", proxy_test),
        web.post("/api/control", control),
        web.get("/api/music/trending", music_trending),
        web.get("/api/music/search", music_search),
        web.post("/api/music/default", music_default),
        web.get("/api/effects", fx_list),
        web.post("/api/effects/settings", fx_settings),
    ])
    return app


def _small_jpg(src: Path, dst: Path, width: int = 360):
    from PIL import Image
    with Image.open(src) as im:
        im = im.convert("RGB")
        im.thumbnail((width, width * 2))
        im.save(dst, "JPEG", quality=82)


def _to_jpg(src: Path, dst: Path):
    from PIL import Image
    with Image.open(src) as im:
        im.convert("RGB").save(dst, "JPEG", quality=92)


async def start_web(app: web.Application, host: str, port: int) -> web.AppRunner:
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    await web.TCPSite(runner, host, port).start()
    log.info("Mini App paneli http://%s:%s adresinde", host, port)
    return runner
