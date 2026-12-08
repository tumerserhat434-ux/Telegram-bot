"""Telegram botu: Instagram reels takip & otomatik yorum botunu telefondan yönetir."""
import asyncio
import logging
import os
import time
from functools import wraps
from pathlib import Path

from dotenv import load_dotenv
from telegram import (
    BotCommand,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    MenuButtonWebApp,
    ReplyKeyboardMarkup,
    Update,
    WebAppInfo,
)
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from .db import DB
from .insta import Insta
from .monitor import Engine
from .utils import clean_username
from .web import build_app, start_web

load_dotenv()
logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("bot")

DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
TOKEN = os.environ["TELEGRAM_TOKEN"]
ADMIN_IDS = {int(x) for x in os.environ["ADMIN_IDS"].replace(" ", "").split(",") if x}
WEBAPP_URL = os.getenv("WEBAPP_URL", "").strip().rstrip("/")
WEB_HOST = os.getenv("WEB_HOST", "127.0.0.1")
WEB_PORT = int(os.getenv("WEB_PORT", "8080"))

db = DB(DATA_DIR / "bot.db")
# Eski tek hesaplı sürümden geçiş: .env'deki hesap havuzun ilk hesabı olur
LEGACY_USER = os.getenv("IG_USERNAME", "").strip().lstrip("@").lower()
db.migrate_legacy(LEGACY_USER, os.getenv("IG_PASSWORD", ""), os.getenv("IG_PROXY", ""), os.getenv("IG_SESSIONID", ""))
SESSIONS = DATA_DIR / "sessions"
old_session = DATA_DIR / "ig_session.json"
if LEGACY_USER and old_session.exists() and not (SESSIONS / f"{LEGACY_USER}.json").exists():
    SESSIONS.mkdir(parents=True, exist_ok=True)
    old_session.rename(SESSIONS / f"{LEGACY_USER}.json")

MENU = ReplyKeyboardMarkup(
    [["📋 Liste", "👤 Hesaplar", "📊 Durum"], ["💬 Yorumlar", "🕑 Son yorumlar"],
     ["▶️ Başlat", "⏸ Durdur", "🔄 Şimdi kontrol"]],
    resize_keyboard=True,
)

HELP = """🤖 *Instagram Reels Yorum Botu*

📱 /panel — kontrol panelini aç (en kolayı)

*Takip listesi* (tüm Instagram hesapları bu listeyi kullanır)
/ekle kullanici1 kullanici2 … — takibe ekle
/sil kullanici — takipten çıkar
/liste — takip edilenler

*Instagram hesapları* (yorum atanlar — panelden eklenir)
/hesaplar — hesapların durumu

*Yorumlar* (her hesap aynı reels'e farklı bir yorum atar)
/yorumekle Harika olmuş 🔥 — yorum ekle (her satır ayrı yorum)
/yorumlar — yorum havuzu
/yorumsil 3 — 3 numaralı yorumu sil

*Ayarlar*
/aralik 2 — kaç dakikada bir kontrol edilsin
/limit 40 — hesap başına 24 saatte en fazla yorum
/baslat · /durdur — botu aç/kapat
/kontrol — şimdi kontrol et
/durum — durum bilgisi
/son — son atılan yorumlar

*Instagram girişi*
/giris [kullanici] — yeniden giriş yap
/kod [kullanici] 123456 — doğrulama kodu gönder

*Sorun giderme*
/log — sunucudaki son kayıtlar"""


def admin_only(fn):
    @wraps(fn)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if not user or user.id not in ADMIN_IDS:
            if update.message:
                await update.message.reply_text(
                    f"⛔ Yetkin yok. Telegram ID'n: {user.id if user else '?'}\n"
                    "Bu ID'yi .env içindeki ADMIN_IDS'e ekle."
                )
            return
        return await fn(update, context)
    return wrapper


# ---------------- komutlar ----------------
@admin_only
async def start(update: Update, context):
    await update.message.reply_text(HELP, parse_mode="Markdown", reply_markup=MENU)


@admin_only
async def panel(update: Update, context):
    if not WEBAPP_URL:
        await update.message.reply_text(
            "Panel henüz kurulmadı. Sunucuda şu komutu çalıştır:\nbash deploy/setup_webapp.sh"
        )
        return
    await update.message.reply_text(
        "📱 Kontrol panelini açmak için butona dokun:",
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("📱 Paneli Aç", web_app=WebAppInfo(WEBAPP_URL + "/"))]]
        ),
    )


@admin_only
async def add(update: Update, context):
    if not context.args:
        await update.message.reply_text("Kullanım: /ekle kullanici1 kullanici2 …")
        return
    added, exists, bad = [], [], []
    for raw in context.args:
        for part in raw.split(","):
            if not part.strip():
                continue
            u = clean_username(part)
            if not u:
                bad.append(part)
            elif db.add_account(u):
                added.append(u)
            else:
                exists.append(u)
    msg = []
    if added:
        msg.append("✅ Eklendi: " + ", ".join("@" + u for u in added)
                   + "\n(İlk kontrolde mevcut reels'ler kaydedilir, sadece bundan SONRA atılanlara yorum yapılır.)")
    if exists:
        msg.append("ℹ️ Zaten listede: " + ", ".join("@" + u for u in exists))
    if bad:
        msg.append("❌ Geçersiz: " + ", ".join(bad))
    await update.message.reply_text("\n\n".join(msg))
    if added:
        context.application.bot_data["engine"].wake()


@admin_only
async def remove(update: Update, context):
    if not context.args:
        await update.message.reply_text("Kullanım: /sil kullanici")
        return
    out = []
    for raw in context.args:
        u = clean_username(raw)
        out.append(f"🗑 @{u} silindi" if u and db.remove_account(u) else f"❓ {raw} listede yok")
    await update.message.reply_text("\n".join(out))


@admin_only
async def list_accounts(update: Update, context):
    accs = db.accounts()
    if not accs:
        await update.message.reply_text("Liste boş. Eklemek için: /ekle kullanici")
        return
    lines = []
    for a in accs:
        icon = "🟢" if a["active"] else "⚪️"
        state = "ilk kontrol bekleniyor" if a["last_pk"] is None else "takipte"
        lines.append(f"{icon} @{a['username']} — {state}")
    await update.message.reply_text(f"👥 Takip edilen hesaplar ({len(accs)}):\n" + "\n".join(lines))


@admin_only
async def add_comment(update: Update, context):
    text = update.message.text.split(maxsplit=1)
    if len(text) < 2:
        await update.message.reply_text("Kullanım: /yorumekle Harika olmuş 🔥\n(Birden fazla yorum için her birini ayrı satıra yaz.)")
        return
    lines = [ln.strip() for ln in text[1].splitlines() if ln.strip()]
    for ln in lines:
        db.add_comment(ln)
    await update.message.reply_text(f"✅ {len(lines)} yorum eklendi. Havuzda toplam {len(db.comments())} yorum var.")


@admin_only
async def list_comments(update: Update, context):
    cs = db.comments()
    if not cs:
        await update.message.reply_text("Yorum havuzu boş. Eklemek için: /yorumekle Harika olmuş 🔥")
        return
    await update.message.reply_text("💬 Yorum havuzu:\n" + "\n".join(f"{c['id']}. {c['text']}" for c in cs))


@admin_only
async def remove_comment(update: Update, context):
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("Kullanım: /yorumsil 3 (numaralar için /yorumlar)")
        return
    ok = db.remove_comment(int(context.args[0]))
    await update.message.reply_text("🗑 Silindi." if ok else "❓ Bu numarada yorum yok.")


async def _set_int(update, context, key, name, lo, hi):
    if not context.args or not context.args[0].isdigit() or not lo <= int(context.args[0]) <= hi:
        await update.message.reply_text(f"Kullanım: /{name} <{lo}-{hi}>")
        return False
    db.set(key, int(context.args[0]))
    return True


@admin_only
async def interval(update: Update, context):
    if await _set_int(update, context, "interval_min", "aralik", 1, 1440):
        await update.message.reply_text(f"⏱ Kontrol aralığı: {context.args[0]} dakika")
        context.application.bot_data["engine"].wake()


@admin_only
async def limit(update: Update, context):
    if await _set_int(update, context, "daily_limit", "limit", 1, 500):
        await update.message.reply_text(f"📊 Hesap başına günlük yorum limiti: {context.args[0]}")


@admin_only
async def resume(update: Update, context):
    db.set("running", 1)
    context.application.bot_data["engine"].wake()
    await update.message.reply_text("▶️ Bot çalışıyor.")


@admin_only
async def pause(update: Update, context):
    db.set("running", 0)
    await update.message.reply_text("⏸ Bot durduruldu. Tekrar başlatmak için /baslat")


@admin_only
async def check_now(update: Update, context):
    context.application.bot_data["engine"].wake()
    await update.message.reply_text("🔄 Kontrol başlatıldı...")


STATUS_TEXT = {"ready": "🟢 bağlı", "code": "🟡 kod bekliyor", "login": "🔑 giriş yapılıyor",
               "limited": "🛑 molada", "scanrest": "🟢 bağlı (tarama molası, yorum yapıyor)", "error": "🔴 giriş hatası", "off": "⚪️ kapalı"}


@admin_only
async def status(update: Update, context):
    eng: Engine = context.application.bot_data["engine"]
    running = "▶️ Çalışıyor" if eng.setting("running") else "⏸ Durduruldu"
    last = f"{int((time.time() - eng.last_round) / 60)} dk önce" if eng.last_round else "henüz yok"
    await update.message.reply_text(
        f"📊 Durum\n"
        f"Bot: {running}\n"
        f"Instagram hesapları: {len(eng.ready_workers())}/{len(eng.workers)} bağlı\n"
        f"Takip edilen: {len(db.accounts(only_active=True))} hesap\n"
        f"Yorum havuzu: {len(db.comments())}\n"
        f"Kontrol aralığı: {eng.setting('interval_min')} dk\n"
        f"Son 24 saat yorum: {db.comment_count_since(24)}\n"
        f"Son kontrol: {last}",
    )


@admin_only
async def ig_accounts(update: Update, context):
    eng: Engine = context.application.bot_data["engine"]
    if not eng.workers:
        await update.message.reply_text("Henüz Instagram hesabı yok. Panelden ekle: /panel")
        return
    lim = eng.setting("daily_limit")
    lines = [f"{STATUS_TEXT[w.status()]} @{w.username} — bugün {db.comment_count_since(24, w.username)}/{lim}"
             + (f"\n   ⚠️ {w.last_error}" if w.last_error and w.status() != "ready" else "")
             for w in eng.workers.values()]
    await update.message.reply_text("👤 Instagram hesapları:\n" + "\n".join(lines))


@admin_only
async def recent(update: Update, context):
    rows = db.recent_log(15)
    if not rows:
        await update.message.reply_text("Henüz yorum atılmadı.")
        return
    lines = [f"• @{r['ig_user']} → @{r['target']}: “{r['comment']}”\n  instagram.com/reel/{r['code']}/" for r in rows]
    await update.message.reply_text("🕑 Son yorumlar:\n" + "\n".join(lines), disable_web_page_preview=True)


@admin_only
async def code(update: Update, context):
    eng: Engine = context.application.bot_data["engine"]
    args = context.args or []
    if not args or not args[-1].isdigit():
        await update.message.reply_text("Kullanım: /kod 123456  ya da  /kod kullanici 123456")
        return
    user = clean_username(args[0]) if len(args) > 1 else None
    who = eng.provide_code(user, args[-1])
    if who:
        await update.message.reply_text(f"📨 Kod @{who} hesabına iletildi, giriş deneniyor...")
    else:
        waiting = eng.waiting_codes()
        if not waiting:
            await update.message.reply_text("Şu an kod bekleyen hesap yok.")
        else:
            await update.message.reply_text(
                "Birden fazla hesap kod bekliyor, hangisi olduğunu yaz:\n"
                + "\n".join(f"/kod {u} 123456" for u in waiting))


@admin_only
async def logs(update: Update, context):
    """Sunucudaki son bot kayıtlarını Telegram'a gönderir (Termius açmadan hata ayıklamak için)."""
    n = int(context.args[0]) if context.args and context.args[0].isdigit() else 40
    try:
        proc = await asyncio.create_subprocess_exec(
            "journalctl", "-u", "reelsbot", "-n", str(min(n, 200)), "--no-pager", "-o", "short-iso",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT,
        )
        out, _ = await asyncio.wait_for(proc.communicate(), 15)
        text = out.decode(errors="replace").strip() or "Kayıt yok."
    except Exception as e:  # noqa: BLE001
        text = f"Kayıtlar okunamadı: {e}"
    lines = [ln[:300] for ln in text.splitlines()]
    chunk = ""
    for ln in lines[-n:]:
        ln = ln.split("python[", 1)[-1] if "python[" in ln else ln  # satır başındaki gereksiz kısmı kısalt
        if len(chunk) + len(ln) > 3800:
            await update.message.reply_text(chunk)
            chunk = ""
        chunk += ln + "\n"
    if chunk:
        await update.message.reply_text(chunk)


@admin_only
async def relogin(update: Update, context):
    user = clean_username(context.args[0]) if context.args else None
    context.application.bot_data["engine"].force_login(user)
    await update.message.reply_text(f"🔑 {'@' + user if user else 'Tüm hesaplar için'} yeniden giriş başlatıldı.")


BUTTONS = {
    "📋 Liste": list_accounts, "📊 Durum": status, "👤 Hesaplar": ig_accounts, "💬 Yorumlar": list_comments,
    "🕑 Son yorumlar": recent, "▶️ Başlat": resume, "⏸ Durdur": pause, "🔄 Şimdi kontrol": check_now,
}


async def on_button(update: Update, context):
    handler = BUTTONS.get(update.message.text)
    if handler:
        await handler(update, context)


# ---------------- başlatma ----------------
async def post_init(app: Application):
    loop = asyncio.get_running_loop()

    async def notify(text: str):
        for uid in ADMIN_IDS:
            try:
                await app.bot.send_message(uid, text, disable_web_page_preview=True)
            except Exception as e:  # noqa: BLE001
                log.warning("Bildirim gönderilemedi (%s): %s", uid, e)

    def notify_threadsafe(text: str):
        asyncio.run_coroutine_threadsafe(notify(text), loop)

    def make_insta(row) -> Insta:
        return Insta(row["username"], row["password"], SESSIONS / f"{row['username']}.json",
                     notify_threadsafe, row["proxy"] or "", row["sessionid"] or "")

    engine = Engine(db, notify, make_insta)
    app.bot_data["engine"] = engine

    await app.bot.set_my_commands([
        BotCommand("panel", "Kontrol paneli"), BotCommand("start", "Menü ve yardım"), BotCommand("ekle", "Hesap ekle"),
        BotCommand("sil", "Hesap sil"), BotCommand("liste", "Takip listesi"),
        BotCommand("hesaplar", "Instagram hesapları"),
        BotCommand("yorumekle", "Yorum ekle"), BotCommand("yorumlar", "Yorum havuzu"),
        BotCommand("yorumsil", "Yorum sil"), BotCommand("aralik", "Kontrol aralığı (dk)"),
        BotCommand("limit", "Hesap başı günlük limit"), BotCommand("baslat", "Botu başlat"),
        BotCommand("durdur", "Botu durdur"), BotCommand("kontrol", "Şimdi kontrol et"),
        BotCommand("durum", "Durum"), BotCommand("son", "Son yorumlar"),
        BotCommand("giris", "Instagram'a yeniden giriş"), BotCommand("kod", "Doğrulama kodu"),
        BotCommand("log", "Son sistem kayıtları"),
    ])
    app.bot_data["web"] = await start_web(
        build_app(db=db, engine=engine, bot_token=TOKEN, admin_ids=ADMIN_IDS, tmp_dir=DATA_DIR / "tmp"),
        WEB_HOST, WEB_PORT,
    )
    if WEBAPP_URL:
        await app.bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp("Panel", WebAppInfo(WEBAPP_URL + "/"))
        )
    app.bot_data["task"] = asyncio.create_task(engine.run_forever())


def main():
    app = Application.builder().token(TOKEN).post_init(post_init).build()
    for name, fn in [
        ("panel", panel), ("start", start), ("yardim", start), ("help", start),
        ("ekle", add), ("sil", remove), ("liste", list_accounts), ("hesaplar", ig_accounts),
        ("yorumekle", add_comment), ("yorumlar", list_comments), ("yorumsil", remove_comment),
        ("aralik", interval), ("limit", limit), ("baslat", resume), ("durdur", pause),
        ("kontrol", check_now), ("durum", status), ("son", recent),
        ("kod", code), ("giris", relogin), ("log", logs),
    ]:
        app.add_handler(CommandHandler(name, fn))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, admin_only(on_button)))
    log.info("Bot başlatıldı")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
