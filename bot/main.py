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
from .monitor import Monitor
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
for key, env in (("interval_min", "CHECK_INTERVAL_MIN"), ("account_delay", "PER_ACCOUNT_DELAY_SEC")):
    if db.get(key) is None and os.getenv(env):
        db.set(key, os.getenv(env))

MENU = ReplyKeyboardMarkup(
    [["📋 Liste", "📊 Durum"], ["💬 Yorumlar", "🕑 Son yorumlar"],
     ["▶️ Başlat", "⏸ Durdur", "🔄 Şimdi kontrol"]],
    resize_keyboard=True,
)

HELP = """🤖 *Instagram Reels Yorum Botu*

📱 /panel — kontrol panelini aç (en kolayı)

*Hesaplar*
/ekle kullanici1 kullanici2 … — takibe ekle
/sil kullanici — takipten çıkar
/liste — takip edilenler

*Yorumlar* (her reels'e havuzdan rastgele biri atılır)
/yorumekle Harika olmuş 🔥 — yorum ekle (her satır ayrı yorum)
/yorumlar — yorum havuzu
/yorumsil 3 — 3 numaralı yorumu sil

*Ayarlar*
/aralik 10 — kaç dakikada bir kontrol edilsin
/limit 40 — 24 saatte en fazla kaç yorum
/baslat · /durdur — botu aç/kapat
/kontrol — şimdi kontrol et
/durum — durum bilgisi
/son — son atılan yorumlar

*Instagram girişi*
/giris — yeniden giriş yap
/kod 123456 — doğrulama kodu gönder"""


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
        context.application.bot_data["monitor"].wake()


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
    if await _set_int(update, context, "interval_min", "aralik", 2, 1440):
        await update.message.reply_text(f"⏱ Kontrol aralığı: {context.args[0]} dakika")
        context.application.bot_data["monitor"].wake()


@admin_only
async def limit(update: Update, context):
    if await _set_int(update, context, "daily_limit", "limit", 1, 500):
        await update.message.reply_text(f"📊 Günlük yorum limiti: {context.args[0]}")


@admin_only
async def resume(update: Update, context):
    db.set("running", 1)
    mon = context.application.bot_data["monitor"]
    mon.paused_until = 0
    mon.wake()
    await update.message.reply_text("▶️ Bot çalışıyor.")


@admin_only
async def pause(update: Update, context):
    db.set("running", 0)
    await update.message.reply_text("⏸ Bot durduruldu. Tekrar başlatmak için /baslat")


@admin_only
async def check_now(update: Update, context):
    context.application.bot_data["monitor"].wake()
    await update.message.reply_text("🔄 Kontrol başlatıldı...")


@admin_only
async def status(update: Update, context):
    mon: Monitor = context.application.bot_data["monitor"]
    ig: Insta = context.application.bot_data["insta"]
    running = "▶️ Çalışıyor" if mon.setting("running") else "⏸ Durduruldu"
    if mon.paused_until > time.time():
        running = f"🛑 Kısıtlama nedeniyle {int((mon.paused_until - time.time()) / 60)} dk beklemede"
    last = (f"{int((time.time() - mon.last_round) / 60)} dk önce" if mon.last_round else "henüz yok")
    await update.message.reply_text(
        f"📊 Durum\n"
        f"Bot: {running}\n"
        f"Instagram: {'✅ @' + ig.username if ig.logged_in else '❌ giriş yok'}\n"
        f"Takip edilen: {len(db.accounts(only_active=True))} hesap\n"
        f"Yorum havuzu: {len(db.comments())}\n"
        f"Kontrol aralığı: {mon.setting('interval_min')} dk\n"
        f"Son 24 saat yorum: {db.comment_count_since(24)}/{mon.setting('daily_limit')}\n"
        f"Son kontrol: {last}",
    )


@admin_only
async def recent(update: Update, context):
    rows = db.recent_commented(10)
    if not rows:
        await update.message.reply_text("Henüz yorum atılmadı.")
        return
    lines = [f"• @{r['username']} — “{r['comment']}”\n  instagram.com/reel/{r['code']}/  ({r['at']} UTC)" for r in rows]
    await update.message.reply_text("🕑 Son yorumlar:\n" + "\n".join(lines), disable_web_page_preview=True)


@admin_only
async def code(update: Update, context):
    ig: Insta = context.application.bot_data["insta"]
    if not context.args:
        await update.message.reply_text("Kullanım: /kod 123456")
        return
    if ig.codes.provide(context.args[0]):
        await update.message.reply_text("📨 Kod iletildi, giriş deneniyor...")
    else:
        await update.message.reply_text("Şu an kod beklenmiyor.")


@admin_only
async def relogin(update: Update, context):
    context.application.bot_data["monitor"].force_login()
    await update.message.reply_text("🔑 Yeniden giriş başlatıldı.")


BUTTONS = {
    "📋 Liste": list_accounts, "📊 Durum": status, "💬 Yorumlar": list_comments,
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

    insta = Insta(
        os.environ["IG_USERNAME"], os.environ["IG_PASSWORD"],
        DATA_DIR / "ig_session.json", notify_threadsafe, os.getenv("IG_PROXY", ""),
        os.getenv("IG_SESSIONID", ""),
    )
    monitor = Monitor(db, insta, notify)
    app.bot_data.update(insta=insta, monitor=monitor)

    await app.bot.set_my_commands([
        BotCommand("panel", "Kontrol paneli"), BotCommand("start", "Menü ve yardım"), BotCommand("ekle", "Hesap ekle"),
        BotCommand("sil", "Hesap sil"), BotCommand("liste", "Takip listesi"),
        BotCommand("yorumekle", "Yorum ekle"), BotCommand("yorumlar", "Yorum havuzu"),
        BotCommand("yorumsil", "Yorum sil"), BotCommand("aralik", "Kontrol aralığı (dk)"),
        BotCommand("limit", "Günlük yorum limiti"), BotCommand("baslat", "Botu başlat"),
        BotCommand("durdur", "Botu durdur"), BotCommand("kontrol", "Şimdi kontrol et"),
        BotCommand("durum", "Durum"), BotCommand("son", "Son yorumlar"),
        BotCommand("giris", "Instagram'a yeniden giriş"), BotCommand("kod", "Doğrulama kodu"),
    ])
    app.bot_data["web"] = await start_web(
        build_app(db=db, monitor=monitor, insta=insta, bot_token=TOKEN, admin_ids=ADMIN_IDS),
        WEB_HOST, WEB_PORT,
    )
    if WEBAPP_URL:
        await app.bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp("Panel", WebAppInfo(WEBAPP_URL + "/"))
        )
    app.bot_data["task"] = asyncio.create_task(monitor.run_forever())


def main():
    app = Application.builder().token(TOKEN).post_init(post_init).build()
    for name, fn in [
        ("panel", panel), ("start", start), ("yardim", start), ("help", start),
        ("ekle", add), ("sil", remove), ("liste", list_accounts),
        ("yorumekle", add_comment), ("yorumlar", list_comments), ("yorumsil", remove_comment),
        ("aralik", interval), ("limit", limit), ("baslat", resume), ("durdur", pause),
        ("kontrol", check_now), ("durum", status), ("son", recent),
        ("kod", code), ("giris", relogin),
    ]:
        app.add_handler(CommandHandler(name, fn))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, admin_only(on_button)))
    log.info("Bot başlatıldı")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
