"""Telegram botu: X (Twitter) takip & otomatik yanıt botunu telefondan yönetir."""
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
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from .db import DB
from .engine import Engine
from .planner import Planner, fmt_when
from .secret import Vault
from .utils import clean_username
from .web import build_app, start_web
from .accounts import Manager

load_dotenv()
logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("bot")

DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
from . import xfix
xfix.DEBUG_DIR = DATA_DIR / "debug"
from . import browser_login  # noqa: E402
browser_login.DEBUG_DIR = DATA_DIR / "debug"
TOKEN = os.environ["TELEGRAM_TOKEN"]
ADMIN_IDS = {int(x) for x in os.environ["ADMIN_IDS"].replace(" ", "").split(",") if x}
WEBAPP_URL = os.getenv("WEBAPP_URL", "").strip().rstrip("/")
WEB_HOST = os.getenv("WEB_HOST", "127.0.0.1")
WEB_PORT = int(os.getenv("WEB_PORT", "8095"))
SERVICE = os.getenv("SERVICE_NAME", "xbot")

db = DB(DATA_DIR / "bot.db")
db.migrate_single_account(DATA_DIR)   # tek hesaplı sürümden geçiş
vault = Vault(DATA_DIR)

MENU = ReplyKeyboardMarkup(
    [["📋 Liste", "📊 Durum", "💬 Yanıtlar"], ["🗓 Plan", "🕑 Son yanıtlar"], ["▶️ Başlat", "⏸ Durdur"]],
    resize_keyboard=True,
)

HELP = """🐦 *X Yanıt Botu*

Listendeki hesaplar yeni tweet atınca seçtiğin X hesabından otomatik yanıt verir.
Birden fazla X hesabı ekleyebilirsin (her biri kendi proxy'siyle); planlı tweet ve profil her hesapta ayrı çalışır.

📱 /panel — kontrol paneli (hesap ekleme, ayarlar)

*Takip listesi*
/ekle kullanici1 kullanici2 … — takibe ekle
/sil kullanici — takipten çıkar
/liste — takip edilenler

*Yanıtlar* (her satır ayrı yanıt; {ad} ve {kullanici} kullanılabilir)
/yanitekle Harika paylaşım {ad} 🔥
/yanitlar — yanıt havuzu
/yanitsil 3 — 3 numaralı yanıtı sil

*Planlı tweet* (bot en iyi saatte atar)
/tweet @hesap metin — sıraya ekle (bağlantıyı metnin içine yazabilirsin)
📷 Fotoğraf gönder — açıklaması (başında @hesap) tweet metni olur
Tek hesabın varsa @hesap yazmana gerek yok.
/plan — sıradaki tweetler ve saatleri
Profil (foto, ad, kullanıcı adı, biyografi, bağlantı): /panel → Ayarlar

*Ayarlar*
/aralik 5 — hesaplar arası bekleme (sn)
/limit 30 — 24 saatte en fazla yanıt
/baslat · /durdur — botu aç/kapat
/kontrol — şimdi kontrol et
/durum — durum
/son — son yanıtlar

*X hesapları*
Hesaplar panelden eklenir (kullanıcı adı + şifre ya da çerez, ve proxy).
Yanıt atacak hesap: /panel → Takip
/giris [@hesap] — yeniden giriş yap (boşsa hepsi)
/kod 123456 — X'in istediği e-posta / 2FA kodu (çok hesap bekliyorsa /kod @hesap 123456)
/cerez @hesap auth\\_token ct0 — çerezle giriş (mesaj otomatik silinir)
/log — sunucudaki son kayıtlar"""


def admin_only(fn):
    @wraps(fn)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if not user or user.id not in ADMIN_IDS:
            if update.message:
                await update.message.reply_text(
                    f"⛔ Yetkin yok. Telegram ID'n: {user.id if user else '?'}\nBu ID'yi .env içindeki ADMIN_IDS'e ekle.")
            return
        return await fn(update, context)
    return wrapper


def eng(context) -> Engine:
    return context.application.bot_data["engine"]


@admin_only
async def start(update: Update, context):
    await update.message.reply_text(HELP, parse_mode="Markdown", reply_markup=MENU)


@admin_only
async def panel(update: Update, context):
    if not WEBAPP_URL:
        await update.message.reply_text("Panel henüz kurulmadı. Sunucuda: bash deploy/install.sh")
        return
    await update.message.reply_text(
        "📱 Kontrol panelini açmak için dokun:",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📱 Paneli Aç", web_app=WebAppInfo(WEBAPP_URL + "/"))]]),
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
            elif db.add_target(u):
                added.append(u)
            else:
                exists.append(u)
    msg = []
    if added:
        msg.append("✅ Eklendi: " + ", ".join("@" + u for u in added)
                   + "\n(Sadece bundan SONRA atılan tweetlere yanıt verilir.)")
    if exists:
        msg.append("ℹ️ Zaten listede: " + ", ".join("@" + u for u in exists))
    if bad:
        msg.append("❌ Geçersiz: " + ", ".join(bad))
    await update.message.reply_text("\n\n".join(msg))
    if added:
        eng(context).wake()


@admin_only
async def remove(update: Update, context):
    if not context.args:
        await update.message.reply_text("Kullanım: /sil kullanici")
        return
    out = []
    for raw in context.args:
        u = clean_username(raw)
        row = db.remove_target(u) if u else None
        if row:
            if row["in_list"]:
                await eng(context).remove_from_list(row["user_id"])
            out.append(f"🗑 @{u} silindi")
        else:
            out.append(f"❓ {raw} listede yok")
    await update.message.reply_text("\n".join(out))


@admin_only
async def list_targets(update: Update, context):
    ts = db.targets()
    if not ts:
        await update.message.reply_text("Liste boş. Eklemek için: /ekle kullanici")
        return
    counts = db.reply_counts()
    lines = [f"{'🟢' if t['active'] else '⚪️'} @{t['username']}"
             + (f" ({t['name']})" if t["name"] else "") + f" — {counts.get(t['username'], 0)} yanıt"
             + (f"\n   ⚠️ {t['last_error']}" if t["last_error"] else "") for t in ts]
    await update.message.reply_text(f"👥 Takip edilenler ({len(ts)}):\n" + "\n".join(lines))


@admin_only
async def add_reply(update: Update, context):
    text = update.message.text.split(maxsplit=1)
    if len(text) < 2:
        await update.message.reply_text("Kullanım: /yanitekle Harika paylaşım {ad} 🔥\n(Birden fazla için her birini ayrı satıra yaz.)")
        return
    lines = [ln.strip() for ln in text[1].splitlines() if ln.strip()]
    long = [ln for ln in lines if len(ln) > 280]
    if long:
        await update.message.reply_text("❌ Yanıt en fazla 280 karakter olabilir.")
        return
    for ln in lines:
        db.add_reply(ln)
    await update.message.reply_text(f"✅ {len(lines)} yanıt eklendi. Havuzda {len(db.replies())} yanıt var.")


@admin_only
async def list_replies(update: Update, context):
    rs = db.replies()
    if not rs:
        await update.message.reply_text("Yanıt havuzu boş. Eklemek için: /yanitekle Harika paylaşım 🔥")
        return
    await update.message.reply_text("💬 Yanıt havuzu:\n" + "\n".join(f"{r['id']}. {r['text']}" for r in rs))


@admin_only
async def remove_reply(update: Update, context):
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("Kullanım: /yanitsil 3 (numaralar için /yanitlar)")
        return
    await update.message.reply_text("🗑 Silindi." if db.remove_reply(int(context.args[0])) else "❓ Bu numarada yanıt yok.")


async def _set_int(update, context, key, name, lo, hi):
    if not context.args or not context.args[0].isdigit() or not lo <= int(context.args[0]) <= hi:
        await update.message.reply_text(f"Kullanım: /{name} <{lo}-{hi}>")
        return False
    db.set(key, int(context.args[0]))
    eng(context).wake()
    return True


@admin_only
async def interval(update: Update, context):
    if await _set_int(update, context, "each_gap_sec", "aralik", 1, 600):
        n = len(db.targets(only_active=True))
        await update.message.reply_text(f"⏱ Hesaplar arası bekleme: {context.args[0]} sn "
                                        f"(1 tur ≈ {n * int(context.args[0])} sn, {n} hesap)")


@admin_only
async def limit(update: Update, context):
    if await _set_int(update, context, "daily_limit", "limit", 1, 300):
        await update.message.reply_text(f"📊 Günlük yanıt limiti: {context.args[0]}")


@admin_only
async def resume(update: Update, context):
    db.set("running", 1)
    eng(context).wake()
    await update.message.reply_text("▶️ Bot çalışıyor.")


@admin_only
async def pause(update: Update, context):
    db.set("running", 0)
    await update.message.reply_text("⏸ Bot durduruldu. Tekrar başlatmak için /baslat")


@admin_only
async def check_now(update: Update, context):
    eng(context).wake()
    await update.message.reply_text("🔄 Kontrol başlatıldı...")


STATUS_TEXT = {"code": "🔐 kod bekliyor (/kod 123456)", "noacc": "➕ X hesabı eklenmedi", "login": "🔑 giriş yapılıyor", "error": "🔴 giriş hatası",
               "limited": "🛑 molada", "stopped": "⏸ durduruldu", "replying": "💬 yanıt yazıyor",
               "checking": "🔄 tarıyor", "running": "🟢 çalışıyor"}


ACC_STATUS = {"ready": "🟢 bağlı", "code": "🔐 kod bekliyor", "login": "🔑 giriş yapılıyor", "error": "🔴 giriş hatası",
              "limited": "🛑 molada", "noacc": "➕ bilgi yok"}


def mgr(context) -> Manager:
    return context.application.bot_data["manager"]


@admin_only
async def status(update: Update, context):
    e = eng(context)
    last = f"{int(time.time() - e.last_round)} sn önce" if e.last_round else "henüz yok"
    lines = [
        "📊 Durum",
        f"Yanıt botu: {STATUS_TEXT[e.status()]}" + (f" ({e.acc.label})" if e.acc else ""),
        f"Takip edilen: {len(db.targets(only_active=True))} · yanıt havuzu: {len(db.replies())}",
        f"Son 24 saat: {db.reply_count_since(24)}/{e.setting('daily_limit')} yanıt",
        (f"Tarama: tek tek, hesap başı {e.setting('each_gap_sec')} sn" if e.each_mode
         else f"Tarama: gizli liste, {e.setting('list_gap_sec')} sn'de bir") + f" · son tur: {last}",
    ]
    if e.scan_paused_until > time.time():
        lines.append(f"🛑 Tarama molası: {int((e.scan_paused_until - time.time()) / 60) + 1} dk")
    lines.append("")
    lines.append("👤 Hesaplar:")
    for a in mgr(context).all():
        st = a.status()
        line = f"{ACC_STATUS.get(st, st)} {a.label} · sırada {len(db.queued_posts(a.id))} tweet"
        if st == "limited":
            line += f" · {int((a.paused_until - time.time()) / 60) + 1} dk mola"
        if a.last_error and st in ("error", "login"):
            line += f"\n   ⚠️ {a.last_error[:150]}"
        lines.append(line)
    if not mgr(context).accounts:
        lines.append("Henüz hesap yok. /panel → Ayarlar → Hesap ekle")
    await update.message.reply_text("\n".join(lines))


@admin_only
async def recent(update: Update, context):
    rows = [r for r in db.recent_tweets(30) if r["status"] == "done"][:15]
    if not rows:
        await update.message.reply_text("Henüz yanıt atılmadı.")
        return
    lines = [f"• @{r['target']}: “{r['reply_text']}”\n  x.com/{r['target']}/status/{r['tweet_id']}" for r in rows]
    await update.message.reply_text("🕑 Son yanıtlar:\n" + "\n".join(lines), disable_web_page_preview=True)


def _pick_account(context, args: list[str]):
    """Komutun başında @hesap varsa onu, yoksa tek hesap varsa onu döner: (hesap, kalan argümanlar, hata)."""
    m = mgr(context)
    if args and args[0].startswith("@"):
        acc = m.by_username(args[0])
        if not acc:
            return None, args, f"{args[0]} adında bir hesap yok. Hesaplar: " + ", ".join(a.label for a in m.all())
        return acc, args[1:], None
    if len(m.accounts) == 1:
        return m.all()[0], args, None
    if not m.accounts:
        return None, args, "Henüz hesap yok. /panel → Ayarlar → Hesap ekle"
    return None, args, "Birden fazla hesap var, başına hangisi olduğunu yaz: " + ", ".join(a.label for a in m.all())


@admin_only
async def cookie_login(update: Update, context):
    try:
        await update.message.delete()  # çerezler sohbette kalmasın
    except Exception:  # noqa: BLE001
        pass
    acc, args, err = _pick_account(context, context.args or [])
    if err or not args or len(args[0]) < 20:
        await update.effective_chat.send_message(
            (err + "\n" if err else "") + "Kullanım: /cerez [@hesap] AUTH_TOKEN CT0\n(Yeni hesap eklemek için panel daha kolay.)")
        return
    acc.x.save_cookie_login(args[0], args[1] if len(args) > 1 else "")
    acc.force_login()
    await update.effective_chat.send_message(f"🔑 {acc.label}: çerezler kaydedildi (mesajın silindi), giriş deneniyor...")


@admin_only
async def code(update: Update, context):
    args = context.args or []
    waiting = [a for a in mgr(context).all() if a.x.codes.waiting]
    if not args:
        await update.message.reply_text("Kullanım: /kod 123456  (birden fazla hesap kod bekliyorsa: /kod @hesap 123456)")
        return
    if args[0].startswith("@"):
        acc = mgr(context).by_username(args[0])
        waiting = [acc] if acc and acc.x.codes.waiting else []
        args = args[1:]
    if not waiting:
        await update.message.reply_text("Şu an kod bekleyen hesap yok. Giriş için: /giris")
        return
    if len(waiting) > 1:
        await update.message.reply_text("Birden fazla hesap kod bekliyor, hangisi olduğunu yaz:\n"
                                        + "\n".join(f"/kod {a.label} 123456" for a in waiting))
        return
    if not args:
        await update.message.reply_text("Kodu da yaz: /kod 123456")
        return
    waiting[0].x.codes.provide(" ".join(args))
    try:
        await update.message.delete()
    except Exception:  # noqa: BLE001
        pass
    await update.effective_chat.send_message(f"📨 {waiting[0].label}: kod X'e gönderildi, giriş deneniyor...")


@admin_only
async def relogin(update: Update, context):
    m = mgr(context)
    accs = m.all()
    if context.args and context.args[0].startswith("@"):
        acc = m.by_username(context.args[0])
        accs = [acc] if acc else []
    accs = [a for a in accs if a.x.configured]
    if not accs:
        await update.message.reply_text("Giriş yapılacak hesap yok. /panel → Ayarlar → Hesaplar")
        return
    for a in accs:
        a.force_login()
    await update.message.reply_text("🔑 Yeniden giriş başlatıldı: " + ", ".join(a.label for a in accs))


@admin_only
async def logs(update: Update, context):
    n = int(context.args[0]) if context.args and context.args[0].isdigit() else 40
    try:
        proc = await asyncio.create_subprocess_exec(
            "journalctl", "-u", SERVICE, "-n", str(min(n, 200)), "--no-pager", "-o", "short-iso",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
        out, _ = await asyncio.wait_for(proc.communicate(), 15)
        text = out.decode(errors="replace").strip() or "Kayıt yok."
    except Exception as e:  # noqa: BLE001
        text = f"Kayıtlar okunamadı: {e}"
    chunk = ""
    for ln in text.splitlines()[-n:]:
        ln = (ln.split("python[", 1)[-1] if "python[" in ln else ln)[:300]
        if len(chunk) + len(ln) > 3800:
            await update.message.reply_text(chunk)
            chunk = ""
        chunk += ln + "\n"
    if chunk:
        await update.message.reply_text(chunk)


def planner_of(context) -> Planner:
    return context.application.bot_data["planner"]


@admin_only
async def tweet_cmd(update: Update, context):
    text = update.message.text.split(maxsplit=1)
    if len(text) < 2:
        await update.message.reply_text("Kullanım: /tweet [@hesap] Bugün harika bir gün ☀️\n"
                                        "Fotoğraflı tweet için fotoğrafı açıklamasıyla gönder (açıklamanın başına @hesap).")
        return
    await _queue(update, context, text[1].strip(), [])


async def _queue(update, context, text, images):
    from .utils import tweet_length
    first, _, rest = text.partition(" ")
    acc, left, err = _pick_account(context, [first] if first.startswith("@") else [])
    if first.startswith("@") and acc:
        text = rest.strip()
    if err:
        await update.message.reply_text("❌ " + err)
        return
    if tweet_length(text) > 280:
        await update.message.reply_text(f"❌ Tweet çok uzun ({tweet_length(text)}/280).")
        return
    if not text and not images:
        await update.message.reply_text("❌ Tweet boş.")
        return
    pl = planner_of(context)
    names = [pl.save_image(b, "jpg") for b in images]
    pid = db.add_post(acc.id, text, "", names)
    pl.wake()
    p = db.post(pid)
    when = fmt_when(p["scheduled_at"]) if p["scheduled_at"] else "saat bekleniyor"
    await update.message.reply_text(f"🗓 {acc.label} sırasına eklendi{' (📷 ' + str(len(names)) + ')' if names else ''}. "
                                    f"Planlanan: {when}\nSaat, sıra ve düzenleme: /panel → Plan")


@admin_only
async def on_photo(update: Update, context):
    photo = update.message.photo[-1]
    f = await photo.get_file()
    data = bytes(await f.download_as_bytearray())
    await _queue(update, context, (update.message.caption or "").strip(), [data])


@admin_only
async def plan_cmd(update: Update, context):
    out = []
    for a in mgr(context).all():
        q = sorted(db.queued_posts(a.id), key=lambda r: r["scheduled_at"] or 9e18)
        out.append(f"👤 {a.label} ({len(q)})")
        out += [f"  • {fmt_when(p['scheduled_at']) if p['scheduled_at'] else '⏳'}{' 🧪' if p['explore'] else ''}"
                f"{' 📌' if p['manual_at'] else ''}{' 📷' if p['images'] else ''} — {(p['text'] or p['link'] or '')[:60]}"
                for p in q[:8]]
        if len(q) > 8:
            out.append(f"  … {len(q) - 8} tweet daha")
    if not out:
        await update.message.reply_text("Henüz hesap yok. /panel → Ayarlar → Hesap ekle")
        return
    on = planner_of(context).setting("post_running")
    await update.message.reply_text(f"🗓 Sıradaki tweetler{'' if on else ' — ⏸ otomatik paylaşım KAPALI'}\n"
                                    + "\n".join(out) + "\n\n🧪 deneme saati · 📌 senin seçtiğin saat")


BUTTONS = {"🗓 Plan": plan_cmd, "📋 Liste": list_targets, "📊 Durum": status, "💬 Yanıtlar": list_replies,
           "🕑 Son yanıtlar": recent, "▶️ Başlat": resume, "⏸ Durdur": pause}


async def on_button(update: Update, context):
    handler = BUTTONS.get(update.message.text)
    if handler:
        await handler(update, context)


async def post_init(app: Application):
    async def notify(text: str):
        for uid in ADMIN_IDS:
            try:
                await app.bot.send_message(uid, text, disable_web_page_preview=True)
            except Exception as e:  # noqa: BLE001
                log.warning("Bildirim gönderilemedi (%s): %s", uid, e)

    async def send_shot(png, caption):
        for uid in ADMIN_IDS:
            try:
                with open(png, "rb") as f:
                    await app.bot.send_photo(uid, f, caption=caption)
            except Exception as e:  # noqa: BLE001
                log.warning("Ekran görüntüsü gönderilemedi (%s): %s", uid, e)

    browser_login.on_screenshot = send_shot
    manager = Manager(db, vault, DATA_DIR / "sessions", notify)
    manager.sync()
    engine = Engine(db, manager, notify)
    planner = Planner(db, manager, DATA_DIR / "media", notify)
    app.bot_data["manager"] = manager
    app.bot_data["engine"] = engine
    app.bot_data["planner"] = planner
    await app.bot.set_my_commands([
        BotCommand("panel", "Kontrol paneli"), BotCommand("start", "Menü ve yardım"),
        BotCommand("ekle", "Takibe ekle"), BotCommand("sil", "Takipten çıkar"), BotCommand("liste", "Takip listesi"),
        BotCommand("yanitekle", "Yanıt ekle"), BotCommand("yanitlar", "Yanıt havuzu"), BotCommand("yanitsil", "Yanıt sil"),
        BotCommand("aralik", "Hesaplar arası bekleme (sn)"), BotCommand("limit", "Günlük yanıt limiti"),
        BotCommand("baslat", "Botu başlat"), BotCommand("durdur", "Botu durdur"), BotCommand("kontrol", "Şimdi kontrol et"),
        BotCommand("durum", "Durum"), BotCommand("tweet", "Planlı tweet ekle"), BotCommand("plan", "Sıradaki tweetler"), BotCommand("son", "Son yanıtlar"), BotCommand("cerez", "Çerezle X girişi"),
        BotCommand("giris", "X'e yeniden giriş"), BotCommand("kod", "X doğrulama kodu"), BotCommand("log", "Son sistem kayıtları"),
    ])
    app.bot_data["web"] = await start_web(build_app(db=db, engine=engine, planner=planner, manager=manager, bot_token=TOKEN, admin_ids=ADMIN_IDS),
                                          WEB_HOST, WEB_PORT)
    if WEBAPP_URL:
        await app.bot.set_chat_menu_button(menu_button=MenuButtonWebApp("Panel", WebAppInfo(WEBAPP_URL + "/")))
    app.bot_data["task"] = asyncio.create_task(engine.run_forever())
    app.bot_data["ptask"] = asyncio.create_task(planner.run_forever())


def main():
    app = Application.builder().token(TOKEN).post_init(post_init).build()
    for name, fn in [
        ("panel", panel), ("start", start), ("yardim", start), ("help", start),
        ("ekle", add), ("sil", remove), ("liste", list_targets),
        ("yanitekle", add_reply), ("yanitlar", list_replies), ("yanitsil", remove_reply),
        ("aralik", interval), ("limit", limit), ("baslat", resume), ("durdur", pause),
        ("kontrol", check_now), ("durum", status), ("son", recent),
        ("tweet", tweet_cmd), ("plan", plan_cmd),
        ("cerez", cookie_login), ("giris", relogin), ("kod", code), ("log", logs),
    ]:
        app.add_handler(CommandHandler(name, fn))
    app.add_handler(MessageHandler(filters.PHOTO, on_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, admin_only(on_button)))
    log.info("Bot başlatıldı")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
