"""Reels Zamanlayıcı Botu: videoları sıraya alır, en iyi saatte otomatik paylaşır."""
import asyncio
import logging
import os
import time
import uuid
from functools import wraps
from pathlib import Path

from dotenv import load_dotenv
from telegram import (
    BotCommand,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    MenuButtonWebApp,
    Update,
    WebAppInfo,
)
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from .db import DB
from .engine import Engine
from .media import ensure_mp4, make_thumb, probe
from .story import make_cover
from .secret import Vault
from .utils import fmt_time
from .web import build_app, start_web

load_dotenv()
logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("bot")

DATA_DIR = Path(os.getenv("DATA_DIR", "data")).resolve()
MEDIA_DIR = DATA_DIR / "media"
TOKEN = os.environ["TELEGRAM_TOKEN"]
ADMIN_IDS = {int(x) for x in os.environ["ADMIN_IDS"].replace(" ", "").split(",") if x}
WEBAPP_URL = os.getenv("WEBAPP_URL", "").strip().rstrip("/")
WEB_HOST = os.getenv("WEB_HOST", "127.0.0.1")
WEB_PORT = int(os.getenv("WEB_PORT", "8090"))
TG_MAX_DOWNLOAD = 20 * 1024 * 1024  # Telegram botları en fazla 20 MB indirebilir

db = DB(DATA_DIR / "bot.db")
vault = Vault(DATA_DIR)
_app: Application | None = None


async def send_admins(text: str):
    if not _app:
        return
    for uid in ADMIN_IDS:
        try:
            await _app.bot.send_message(uid, text, disable_web_page_preview=True)
        except Exception as e:  # noqa: BLE001
            log.warning("Bildirim gönderilemedi (%s): %s", uid, e)


engine = Engine(db, vault, DATA_DIR, send_admins)

HELP = """🎬 *Reels Zamanlayıcı*

Videolarını ve açıklamalarını sen eklersin; bot hesabının en iyi saatlerini
analiz eder ve videoyu o saatte *kendisi* paylaşır.

📱 /panel: kontrol paneli (hesap, video, analiz, proxy)
🎥 Bana video gönder: açıklamasıyla birlikte sıraya eklerim (20 MB'a kadar,
daha büyükleri panelden yükle)

/sira: sıradaki videolar ve saatleri
/durum: hesapların durumu
/baslat · /durdur: otomatik paylaşımı aç/kapat
/kod kullanici 123456: Instagram doğrulama kodu"""


def admin_only(fn):
    @wraps(fn)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if not user or user.id not in ADMIN_IDS:
            if update.effective_message:
                await update.effective_message.reply_text(
                    f"⛔ Yetkin yok. Telegram ID'n: {user.id if user else '?'}\n"
                    "Bu ID'yi .env içindeki ADMIN_IDS'e ekle."
                )
            return
        return await fn(update, context)
    return wrapper


def panel_markup():
    if not WEBAPP_URL:
        return None
    return InlineKeyboardMarkup([[InlineKeyboardButton("📱 Paneli Aç", web_app=WebAppInfo(WEBAPP_URL + "/"))]])


@admin_only
async def start(update: Update, context):
    await update.message.reply_text(HELP, parse_mode="Markdown", reply_markup=panel_markup())


@admin_only
async def panel(update: Update, context):
    if not WEBAPP_URL:
        await update.message.reply_text("Panel henüz kurulmadı. Sunucuda: bash deploy/install.sh")
        return
    await update.message.reply_text("📱 Kontrol paneli:", reply_markup=panel_markup())


@admin_only
async def queue_cmd(update: Update, context):
    items = [p for p in db.queue() if p["status"] in ("queued", "failed")]
    if not items:
        await update.message.reply_text("📭 Sırada video yok. Bana video gönder ya da panelden ekle.")
        return
    lines = ["📅 *Sıradaki videolar*"]
    for p in items[:25]:
        cap = (p["caption"] or "").replace("\n", " ")[:40]
        mark = "❌ hata" if p["status"] == "failed" else fmt_time(p["planned_at"])
        flag = " 🧪" if p["explore"] else ""
        lines.append(f"• @{p['username']}: {mark}{flag}  {cap}")
    lines.append("\n🧪 = bot bu saati deniyor (öğrenme)")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


@admin_only
async def status_cmd(update: Update, context):
    if not engine.workers:
        await update.message.reply_text("Henüz hesap yok. /panel → Hesaplar → Hesap ekle")
        return
    names = {"ready": "✅ hazır", "login": "⏳ giriş yapıyor", "code": "🔐 kod bekliyor",
             "error": "❌ hata", "wait": "⏳ bekliyor"}
    lines = [f"{'▶️ Otomatik paylaşım açık' if db.get('running') else '⏸ Otomatik paylaşım kapalı'}"]
    for u, w in engine.workers.items():
        q = sum(1 for p in db.queue(u) if p["status"] == "queued")
        line = f"@{u}: {names.get(w.status(), w.status())}, sırada {q}"
        if w.last_error and not w.ready:
            line += f"\n   ↳ {w.last_error}"
        lines.append(line)
    await update.message.reply_text("\n".join(lines))


@admin_only
async def run_cmd(update: Update, context):
    on = update.message.text.startswith("/baslat")
    db.set("running", int(on))
    engine.wake()
    await update.message.reply_text("▶️ Otomatik paylaşım açıldı." if on else "⏸ Otomatik paylaşım durduruldu.")


@admin_only
async def code_cmd(update: Update, context):
    args = context.args
    if len(args) == 1 and len(engine.waiting_codes()) == 1:
        args = [engine.waiting_codes()[0], args[0]]
    if len(args) != 2:
        await update.message.reply_text("Kullanım: /kod kullanici 123456")
        return
    u, code = args[0].lstrip("@").lower(), args[1]
    ok = engine.provide_code(u, code)
    await update.message.reply_text("✅ Kod gönderildi." if ok else "Bu hesap şu an kod beklemiyor.")


# ---------- Telegram'dan video ekleme ----------
@admin_only
async def on_video(update: Update, context):
    msg = update.message
    media = msg.video or msg.document
    if not media:
        return
    if msg.document and not (msg.document.mime_type or "").startswith("video/"):
        return
    if media.file_size and media.file_size > TG_MAX_DOWNLOAD:
        await msg.reply_text("📦 Video 20 MB'dan büyük, Telegram botlara indirtmiyor.\nPanelden yükle 👇",
                             reply_markup=panel_markup())
        return
    accounts = [a["username"] for a in db.accounts() if a["active"]]
    if not accounts:
        await msg.reply_text("Önce panelden bir Instagram hesabı ekle.", reply_markup=panel_markup())
        return
    key = uuid.uuid4().hex[:10]
    context.bot_data.setdefault("pending", {})[key] = {"file_id": media.file_id, "caption": msg.caption or ""}
    if len(accounts) == 1:
        await add_from_telegram(msg, context, key, accounts[0])
        return
    buttons = [[InlineKeyboardButton(f"@{u}", callback_data=f"add:{key}:{u}")] for u in accounts]
    await msg.reply_text("Bu video hangi hesaba?", reply_markup=InlineKeyboardMarkup(buttons))


async def add_from_telegram(msg, context, key, username):
    item = context.bot_data.get("pending", {}).pop(key, None)
    if not item:
        await msg.reply_text("Bu video artık geçerli değil, tekrar gönder.")
        return
    wait = await msg.reply_text("⏳ Video hazırlanıyor...")
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    path = MEDIA_DIR / f"{uuid.uuid4().hex}.mp4"
    try:
        f = await context.bot.get_file(item["file_id"])
        await f.download_to_drive(path)
        path = await asyncio.to_thread(ensure_mp4, path)
        thumb = await asyncio.to_thread(make_thumb, path, 1.0)
    except Exception as e:  # noqa: BLE001
        path.unlink(missing_ok=True)
        await wait.edit_text(f"❌ Video hazırlanamadı: {e}")
        return
    pid = db.add_post(username, str(path), str(thumb), item["caption"][:2200],
                      music_mode=db.get("default_music"), orig_volume=db.get("default_volume"),
                      effect=db.get("default_effect"))
    await asyncio.to_thread(engine.plan)
    p = db.post(pid)
    cap = "\n📝 Açıklama yok. Panelden ekleyebilirsin." if not item["caption"] else ""
    music = "🎵 Trend müzik eklenecek" if p["music_mode"] == "auto" else "🔇 Müzik eklenmeyecek"
    await wait.edit_text(f"✅ @{username} sırasına eklendi.\n📅 Paylaşım: {fmt_time(p['planned_at'])}\n{music}"
                         f" (panelden değiştirebilirsin){cap}\n🖼 Kapak fotoğrafı için bu mesaja fotoğrafla yanıt ver.")
    context.bot_data.setdefault("msg_post", {})[wait.message_id] = pid
    context.bot_data["last_tg_post"] = (pid, time.time())


@admin_only
async def on_photo(update: Update, context):
    """Fotoğraf = kapak: bot'un "sırasına eklendi" mesajına yanıt olarak ya da son 15 dk'da eklenen videoya."""
    msg = update.message
    pid = None
    if msg.reply_to_message:
        pid = context.bot_data.get("msg_post", {}).get(msg.reply_to_message.message_id)
    if pid is None:
        last = context.bot_data.get("last_tg_post")
        if last and time.time() - last[1] < 15 * 60:
            pid = last[0]
    p = db.post(pid) if pid else None
    if not p or p["status"] not in ("queued", "failed"):
        await msg.reply_text("🖼 Bu fotoğrafı hangi videoya kapak yapacağımı bilmiyorum.\n"
                             "Videoyu bana gönder, gelen \"sırasına eklendi\" mesajına fotoğrafla yanıt ver.")
        return
    raw = MEDIA_DIR / f"{uuid.uuid4().hex}.jpg"
    try:
        f = await context.bot.get_file(msg.photo[-1].file_id)
        await f.download_to_drive(raw)
        info = await asyncio.to_thread(probe, Path(p["video"]))
        ratio = (info.get("width") or 9) / (info.get("height") or 16)
        cover = await asyncio.to_thread(make_cover, raw, MEDIA_DIR / f"{uuid.uuid4().hex}.jpg", ratio)
    except Exception as e:  # noqa: BLE001
        await msg.reply_text(f"❌ Kapak yapılamadı: {e}")
        return
    finally:
        raw.unlink(missing_ok=True)
    if p["cover"]:
        Path(p["cover"]).unlink(missing_ok=True)
    db.update_post(p["id"], cover=str(cover))
    await msg.reply_text(f"✅ Kapak ayarlandı (@{p['username']}, {fmt_time(p['planned_at'])} videosu).")


@admin_only
async def on_callback(update: Update, context):
    q = update.callback_query
    await q.answer()
    parts = (q.data or "").split(":")
    if len(parts) == 3 and parts[0] == "add":
        await q.edit_message_text(f"@{parts[2]} seçildi.")
        await add_from_telegram(q.message, context, parts[1], parts[2])


# ---------- başlatma ----------
async def post_init(app: Application):
    global _app
    _app = app
    await app.bot.set_my_commands([
        BotCommand("panel", "Kontrol paneli"),
        BotCommand("sira", "Sıradaki videolar"),
        BotCommand("durum", "Hesapların durumu"),
        BotCommand("baslat", "Otomatik paylaşımı aç"),
        BotCommand("durdur", "Otomatik paylaşımı kapat"),
        BotCommand("kod", "Instagram doğrulama kodu"),
    ])
    if WEBAPP_URL:
        try:
            await app.bot.set_chat_menu_button(menu_button=MenuButtonWebApp("Panel", WebAppInfo(WEBAPP_URL + "/")))
        except Exception as e:  # noqa: BLE001
            log.warning("Menü butonu ayarlanamadı: %s", e)
    web_app = build_app(db=db, engine=engine, vault=vault, media_dir=MEDIA_DIR,
                        bot_token=TOKEN, admin_ids=ADMIN_IDS)
    app.bot_data["web_runner"] = await start_web(web_app, WEB_HOST, WEB_PORT)
    app.bot_data["engine_task"] = asyncio.create_task(engine.run())


async def post_shutdown(app: Application):
    task = app.bot_data.get("engine_task")
    if task:
        task.cancel()
    runner = app.bot_data.get("web_runner")
    if runner:
        await runner.cleanup()


def main():
    app = (Application.builder().token(TOKEN).post_init(post_init).post_shutdown(post_shutdown)
           .concurrent_updates(True).build())
    app.add_handler(CommandHandler(["start", "yardim"], start))
    app.add_handler(CommandHandler("panel", panel))
    app.add_handler(CommandHandler("sira", queue_cmd))
    app.add_handler(CommandHandler("durum", status_cmd))
    app.add_handler(CommandHandler(["baslat", "durdur"], run_cmd))
    app.add_handler(CommandHandler("kod", code_cmd))
    app.add_handler(MessageHandler(filters.VIDEO | filters.Document.VIDEO, on_video))
    app.add_handler(MessageHandler(filters.PHOTO, on_photo))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
