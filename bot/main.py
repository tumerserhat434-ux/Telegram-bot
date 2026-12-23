"""Telegram botu: Instagram post takip & otomatik yorum botunu telefondan yönetir."""
import asyncio
import logging
import os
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
from telegram.ext import Application, CommandHandler, MessageHandler, filters

from .db import DB
from .engine import Engine
from .insta import Insta
from .proxycheck import test_proxy
from .utils import clean_username, mask_proxy, normalize_proxy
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
SESSIONS = DATA_DIR / "sessions"

db = DB(DATA_DIR / "bot.db")

MENU = ReplyKeyboardMarkup(
    [["👤 Hesaplar", "📊 Durum", "📥 Kuyruk"], ["💬 Yorumlar", "🕑 Son yorumlar"],
     ["▶️ Başlat", "⏸ Durdur"]],
    resize_keyboard=True,
)

HELP = """🤖 *Instagram Post Yorum Botu*

Her Instagram hesabın kendi takip ettiklerini gezer, yeni post atan olursa yorum yapar.
Her posta tek hesap yorum atar, aynı kişinin postlarında hesaplar sırayla döner.

📱 /panel — kontrol paneli (en kolayı)

*Instagram hesapları*
/hesapekle kullanici sifre [proxy] — hesap ekle
/hesapsil kullanici — hesabı sil
/hesaplar — hesapların durumu
/proxytest [kullanici veya proxy] — proxy testi
/yenile [kullanici] — takip listesini Instagram'dan yeniden çek

*Yorumlar*
/yorumekle Harika olmuş 🔥 — yorum ekle (her satır ayrı yorum)
/yorumlar — yorum havuzu
/yorumsil 3 — 3 numaralı yorumu sil

*Ayarlar*
/limit 8 — hesap başına saatte en fazla yorum
/mola 180 60 — 180 dk çalış, 60 dk dinlen
/baslat · /durdur — botu aç/kapat
/durum · /kuyruk · /son — durum, bekleyen postlar, son yorumlar

*Instagram girişi*
/giris [kullanici] — yeniden giriş yap
/kod [kullanici] 123456 — doğrulama kodu gönder"""


def admin_only(fn):
    @wraps(fn)
    async def wrapper(update: Update, context):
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


def eng(context) -> Engine:
    return context.application.bot_data["engine"]


def fmt_min(sec: int | None) -> str:
    if sec is None:
        return "–"
    if sec >= 3600:
        return f"{sec // 3600} sa {(sec % 3600) // 60} dk"
    return f"{max(1, sec // 60)} dk"


STATUS_TEXT = {"ready": "🟢 çalışıyor", "setup": "🛠 hazırlanıyor", "rest": "😴 dinleniyor", "code": "🟡 kod bekliyor",
               "login": "🔑 giriş yapılıyor", "limited": "🛑 kısıtlı (mola)", "error": "🔴 giriş hatası",
               "off": "⚪️ kapalı"}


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
async def ig_add(update: Update, context):
    args = context.args or []
    try:
        await update.message.delete()  # şifre sohbette kalmasın
    except Exception:  # noqa: BLE001
        pass
    if len(args) < 2:
        await update.effective_chat.send_message("Kullanım: /hesapekle kullanici sifre [proxy]")
        return
    u = clean_username(args[0])
    if not u:
        await update.effective_chat.send_message("❌ Geçersiz kullanıcı adı.")
        return
    try:
        proxy = normalize_proxy(args[2]) if len(args) > 2 else ""
    except ValueError as e:
        await update.effective_chat.send_message(f"❌ {e}")
        return
    if not db.ig_add(u, args[1], proxy):
        await update.effective_chat.send_message("ℹ️ Bu hesap zaten ekli.")
        return
    eng(context).sync()
    await update.effective_chat.send_message(
        f"✅ @{u} eklendi{' (proxy: ' + mask_proxy(proxy) + ')' if proxy else ''}. Giriş yapılıyor…\n"
        "(Güvenlik için mesajın silindi.)"
    )


@admin_only
async def ig_remove(update: Update, context):
    u = clean_username(context.args[0]) if context.args else None
    if not u or not db.ig_remove(u):
        await update.message.reply_text("Kullanım: /hesapsil kullanici (hesap listede olmalı)")
        return
    eng(context).sync()
    await update.message.reply_text(f"🗑 @{u} silindi.")


@admin_only
async def ig_accounts(update: Update, context):
    e = eng(context)
    if not e.workers:
        await update.message.reply_text("Henüz Instagram hesabı yok. /hesapekle ya da /panel ile ekle.")
        return
    counts = db.follow_counts()
    lines = []
    for w in e.workers.values():
        st = e.status(w)
        ph, left = e.phase(w)
        extra = f" · {fmt_min(left)} sonra {'mola' if ph == 'work' else 'devam'}" if left is not None else ""
        lines.append(
            f"{STATUS_TEXT[st]} @{w.username}\n"
            f"   son 1 saat {db.count_since(3600, w.username)}/{e.wset(w, 'hourly_limit')} · takip {counts.get(w.username, 0)}{extra}"
            + (f"\n   ⚠️ {w.last_error}" if w.last_error and st not in ("ready", "rest") else "")
        )
    await update.message.reply_text("👤 Instagram hesapları:\n" + "\n".join(lines))


@admin_only
async def proxy_test_cmd(update: Update, context):
    arg = context.args[0] if context.args else ""
    row = db.ig_get(clean_username(arg) or "") if arg else None
    try:
        proxy = (row["proxy"] or "") if row else normalize_proxy(arg)
    except ValueError as e:
        await update.message.reply_text(f"❌ {e}")
        return
    msg = await update.message.reply_text("⏳ Proxy test ediliyor…")
    r = await asyncio.to_thread(test_proxy, proxy)
    if not r["ok"]:
        await msg.edit_text(f"❌ Çalışmıyor: {r.get('error')}")
        return
    ig = {"ok": "erişiyor ✅", "limited": "bu IP'yi sınırlıyor (429) ⚠️"}.get(r.get("instagram"), "erişemiyor ❌")
    await msg.edit_text(
        f"{'✅ Proxy çalışıyor' if proxy else 'ℹ️ Proxy yok — sunucu IP’si'}\n"
        f"IP: {r.get('ip')} {r.get('flag', '')} {r.get('city', '')} {r.get('country', '')}\n"
        f"Hız: {r.get('latency_ms')} ms\nInstagram: {ig}"
    )


@admin_only
async def profile_test_cmd(update: Update, context):
    """/profiltest hesap kişi — hesabın o kişinin postlarını hangi yolla okuyabildiğini dener."""
    if len(context.args) < 2:
        await update.message.reply_text("Kullanım: /profiltest <bot hesabı> <kişi>\nÖrnek: /profiltest naz_arman29 itu1773")
        return
    u, target = clean_username(context.args[0]), clean_username(context.args[1])
    w = eng(context).workers.get(u)
    if w is None or not w.connected:
        await update.message.reply_text(f"@{u} panelde yok ya da şu an bağlı değil.")
        return
    msg = await update.message.reply_text(f"⏳ @{u} ile @{target} profili deneniyor…")
    try:
        lines = await w.call(w.insta.profile_test, target)
    except Exception as e:  # noqa: BLE001
        lines = [f"❌ Test yapılamadı: {e}"]
    await msg.edit_text(f"🔎 @{u} → @{target}\n" + "\n".join(lines))


@admin_only
async def refresh(update: Update, context):
    u = clean_username(context.args[0]) if context.args else None
    eng(context).refresh_follows(u)
    await update.message.reply_text(f"🔄 {'@' + u if u else 'Tüm hesapların'} takip listesi yenilenecek.")


@admin_only
async def add_comment(update: Update, context):
    text = update.message.text.split(maxsplit=1)
    if len(text) < 2:
        await update.message.reply_text("Kullanım: /yorumekle Harika olmuş 🔥\n(Birden fazla yorum için her birini ayrı satıra yaz.)")
        return
    lines = [ln.strip() for ln in text[1].splitlines() if ln.strip()]
    for ln in lines:
        db.add_comment(ln[:300])
    eng(context).wake()
    await update.message.reply_text(f"✅ {len(lines)} yorum eklendi. Havuzda toplam {len(db.comments())} yorum var.")


@admin_only
async def list_comments(update: Update, context):
    cs = db.comments()
    if not cs:
        await update.message.reply_text("Yorum havuzu boş. Eklemek için: /yorumekle Harika olmuş 🔥")
        return
    text = "💬 Yorum havuzu:\n" + "\n".join(f"{c['id']}. {c['text']}" for c in cs)
    for i in range(0, len(text), 4000):
        await update.message.reply_text(text[i:i + 4000])


@admin_only
async def remove_comment(update: Update, context):
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("Kullanım: /yorumsil 3 (numaralar için /yorumlar)")
        return
    ok = db.remove_comment(int(context.args[0]))
    await update.message.reply_text("🗑 Silindi." if ok else "❓ Bu numarada yorum yok.")


@admin_only
async def limit(update: Update, context):
    a = context.args or []
    if not a or not a[0].isdigit() or not 1 <= int(a[0]) <= 30:
        await update.message.reply_text("Kullanım: /limit 8  (hesap başına saatte 1-30 yorum)")
        return
    db.set("hourly_limit", int(a[0]))
    eng(context).wake_all()
    await update.message.reply_text(f"📊 Hesap başına saatte en fazla {a[0]} yorum (saate yayılarak).")


@admin_only
async def rest(update: Update, context):
    a = context.args or []
    if len(a) != 2 or not all(x.isdigit() for x in a) or not 30 <= int(a[0]) <= 720 or not 0 <= int(a[1]) <= 300:
        await update.message.reply_text("Kullanım: /mola 180 60  (çalışma 30-720 dk, dinlenme 0-300 dk; 0 = dinlenme yok)")
        return
    db.set("work_min", int(a[0]))
    db.set("rest_min", int(a[1]))
    eng(context).wake_all()
    await update.message.reply_text(f"😴 Her hesap {a[0]} dk çalışıp {a[1]} dk dinlenecek.")


@admin_only
async def resume(update: Update, context):
    db.set("running", 1)
    eng(context).wake_all()
    await update.message.reply_text("▶️ Bot çalışıyor.")


@admin_only
async def pause(update: Update, context):
    db.set("running", 0)
    await update.message.reply_text("⏸ Bot durduruldu. Tekrar başlatmak için /baslat")


@admin_only
async def status(update: Update, context):
    e = eng(context)
    workers = list(e.workers.values())
    sts = [e.status(w) for w in workers]
    await update.message.reply_text(
        f"📊 Durum\n"
        f"Bot: {'▶️ Çalışıyor' if e.setting('running') else '⏸ Durduruldu'}\n"
        f"Instagram hesapları: {sts.count('ready')} çalışıyor, {sts.count('rest')} dinleniyor, "
        f"toplam {len(workers)}\n"
        f"Takip edilen kişi: {db.target_count()}\n"
        f"Kuyruk: {len(db.pending_posts())} post\n"
        f"Yorum havuzu: {len(db.comments())}\n"
        f"Saatlik limit (hesap başı): {e.setting('hourly_limit')}\n"
        f"Çalışma/dinlenme: {e.setting('work_min')} / {e.setting('rest_min')} dk\n"
        f"Son 1 saat: {db.count_since(3600)} yorum · son 24 saat: {db.count_since(86400)}"
    )


@admin_only
async def queue(update: Update, context):
    rows = db.pending_posts()
    if not rows:
        await update.message.reply_text("📥 Kuyruk boş.")
        return
    lines = [f"• @{p['target']} — instagram.com/p/{p['code']}/" for p in rows[:30]]
    await update.message.reply_text(f"📥 Yorum bekleyen {len(rows)} post:\n" + "\n".join(lines),
                                    disable_web_page_preview=True)


@admin_only
async def recent(update: Update, context):
    rows = db.recent_log(15)
    if not rows:
        await update.message.reply_text("Henüz yorum atılmadı.")
        return
    lines = [f"• @{r['ig_user']} → @{r['target']}: “{r['comment']}”\n  instagram.com/p/{r['code']}/" for r in rows]
    await update.message.reply_text("🕑 Son yorumlar:\n" + "\n".join(lines), disable_web_page_preview=True)


@admin_only
async def code(update: Update, context):
    e = eng(context)
    args = context.args or []
    if not args or not args[-1].isdigit():
        await update.message.reply_text("Kullanım: /kod 123456  ya da  /kod kullanici 123456")
        return
    user = clean_username(args[0]) if len(args) > 1 else None
    who = e.provide_code(user, args[-1])
    if who:
        await update.message.reply_text(f"📨 Kod @{who} hesabına iletildi, giriş deneniyor...")
        return
    waiting = e.waiting_codes()
    if not waiting:
        await update.message.reply_text("Şu an kod bekleyen hesap yok.")
    else:
        await update.message.reply_text(
            "Birden fazla hesap kod bekliyor, hangisi olduğunu yaz:\n"
            + "\n".join(f"/kod {u} 123456" for u in waiting))


@admin_only
async def relogin(update: Update, context):
    user = clean_username(context.args[0]) if context.args else None
    eng(context).force_login(user)
    await update.message.reply_text(f"🔑 {'@' + user if user else 'Tüm hesaplar için'} yeniden giriş başlatıldı.")


BUTTONS = {
    "👤 Hesaplar": ig_accounts, "📊 Durum": status, "📥 Kuyruk": queue, "💬 Yorumlar": list_comments,
    "🕑 Son yorumlar": recent, "▶️ Başlat": resume, "⏸ Durdur": pause,
}


async def on_button(update: Update, context):
    handler = BUTTONS.get(update.message.text)
    if handler:
        await handler(update, context)


COMMANDS = [
    ("panel", panel, "Kontrol paneli"), ("start", start, "Menü ve yardım"),
    ("hesapekle", ig_add, "Instagram hesabı ekle"), ("hesapsil", ig_remove, "Instagram hesabı sil"),
    ("hesaplar", ig_accounts, "Instagram hesapları"), ("proxytest", proxy_test_cmd, "Proxy testi"),
    ("yenile", refresh, "Takip listesini yenile"),
    ("yorumekle", add_comment, "Yorum ekle"), ("yorumlar", list_comments, "Yorum havuzu"),
    ("yorumsil", remove_comment, "Yorum sil"), ("limit", limit, "Saatlik yorum limiti"),
    ("profiltest", profile_test_cmd, "Hesabın bir profili okuyup okuyamadığını dene"),
    ("mola", rest, "Çalışma/dinlenme süresi"), ("baslat", resume, "Botu başlat"),
    ("durdur", pause, "Botu durdur"), ("durum", status, "Durum"), ("kuyruk", queue, "Bekleyen postlar"),
    ("son", recent, "Son yorumlar"), ("giris", relogin, "Instagram'a yeniden giriş"),
    ("kod", code, "Doğrulama kodu"),
]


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

    def make_insta(row):
        if "phone" in row.keys() and row["phone"]:   # 📱 Telefon modu
            from .phone import PhoneInsta, phone_key, pick_phone_device
            return PhoneInsta(row, DATA_DIR / "phones", notify_threadsafe, pick_phone_device(phone_key(row)))
        return Insta(row["username"], row["password"], SESSIONS / f"{row['username']}.json",
                     notify_threadsafe, row["proxy"] or "", row["sessionid"] or "")

    async def send_to(chat_id: int, text: str):
        await app.bot.send_message(chat_id, text, disable_web_page_preview=False)

    engine = Engine(db, notify, make_insta, send_to)
    app.bot_data["engine"] = engine

    await app.bot.set_my_commands([BotCommand(n, d) for n, _, d in COMMANDS])
    app.bot_data["web"] = await start_web(
        build_app(db=db, engine=engine, bot_token=TOKEN, admin_ids=ADMIN_IDS, data_dir=DATA_DIR),
        WEB_HOST, WEB_PORT,
    )
    if WEBAPP_URL:
        await app.bot.set_chat_menu_button(menu_button=MenuButtonWebApp("Panel", WebAppInfo(WEBAPP_URL + "/")))
    app.bot_data["task"] = asyncio.create_task(engine.run_forever())


def main():
    app = Application.builder().token(TOKEN).post_init(post_init).build()
    for name, fn, _ in COMMANDS:
        app.add_handler(CommandHandler(name, fn))
    app.add_handler(CommandHandler(["yardim", "help"], start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, admin_only(on_button)))
    log.info("Bot başlatıldı")
    app.run_polling(allowed_updates=Update.ALL_TYPES)
    # Instagram istekleri arka plan iş parçacıklarında sürüyor olabilir; onları beklemeden çık
    # (yoksa "systemctl restart" dakikalarca takılır)
    log.info("Bot durduruldu")
    logging.shutdown()
    os._exit(0)


if __name__ == "__main__":
    main()
