# 📸 Instagram Reels Yorum Botu (Telegram ile Yönetim)

Listeye eklediğin Instagram hesaplarını sürekli kontrol eder, **yeni bir Reels atıldığı anda kendi hesabından yorum yapar** ve sana Telegram'dan haber verir. Her şeyi telefondan Telegram botu üzerinden yönetirsin.

## Nasıl çalışır?
1. Panelden yorum atacak **Instagram hesaplarını** (her birine ayrı proxy ile) eklersin.
2. **Takip listesine** 10-50 hedef hesap eklersin; tüm Instagram hesapları bu ortak listeyle çalışır.
3. Her turda (varsayılan 2 dk) takip listesi hesaplara bölünür ve **paralel** taranır.
4. Yeni reels bulununca **tüm hesaplar**, aralarında 15 sn boşlukla, her biri **farklı** bir yorumla yorum atar.
5. Sadece hedef listeye eklendikten SONRA atılan reels'lere yorum yapılır.
6. Kısıtlanan hesap 1 saat dinlenir, diğerleri devam eder. Her hesabın günlük limiti vardır.

## Kurulum

### 1) Telegram botu oluştur
- Telegram'da **@BotFather** → `/newbot` → token'ı kopyala.
- **@userinfobot**'a yazıp kendi Telegram ID'ni öğren.

### 2) Kodu çalıştır (bilgisayar / VPS / sunucu) — Python 3.11 veya üstü gerekir
```bash
git clone <bu repo>
cd Telegram-bot
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # sonra .env'yi düzenle
python -m bot.main
```

`.env` içine şunları yaz:
| Değişken | Açıklama |
|---|---|
| `TELEGRAM_TOKEN` | BotFather'dan aldığın token |
| `ADMIN_IDS` | Senin Telegram ID'n (sadece sen yönetebilirsin) |
| `IG_USERNAME` / `IG_PASSWORD` | Yorum atacak Instagram hesabı |
| `IG_PROXY` | (İsteğe bağlı) proxy |

> Bot 7/24 çalışsın istiyorsan bir VPS'te (ör. Hetzner, DigitalOcean, Oracle Free) `screen`/`tmux` veya systemd ile çalıştır. Telefonun kapalıyken de çalışmaya devam eder.

### 3) Telegram'dan kullan
Bota `/start` yaz, menü butonları gelir.

| Komut | Ne yapar |
|---|---|
| `/ekle ali veli ayse` | Hesapları takibe ekler (`@ali` veya profil linki de olur) |
| `/sil ali` | Takipten çıkarır |
| `/liste` | Takip edilenler |
| `/yorumekle Harika 🔥` | Yorum havuzuna ekler (her satır ayrı yorum) |
| `/yorumlar` · `/yorumsil 2` | Havuzu gör / sil |
| `/aralik 10` | Kontrol aralığı (dakika) |
| `/limit 40` | 24 saatte maksimum yorum |
| `/baslat` · `/durdur` | Botu aç / kapat |
| `/kontrol` | Hemen kontrol et |
| `/durum` · `/son` | Durum / son atılan yorumlar |
| `/giris` · `/kod 123456` | Instagram'a yeniden giriş / doğrulama kodu |

İlk girişte Instagram SMS/e-posta kodu veya 2FA kodu isterse bot sana Telegram'dan yazar, `/kod 123456` ile gönderirsin. Oturum `data/ig_session.json`'a kaydedilir, her seferinde tekrar giriş yapmaz.

## 📱 Mini App paneli
Bot'u komut yazmadan, butonlu bir panelden yönetebilirsin (hesaplar, yorumlar, aktivite, ayarlar).
Sunucuda bir kere şunu çalıştır:
```bash
cd ~/Telegram-bot && git pull && bash deploy/setup_webapp.sh
```
Betik ücretsiz bir `<ip>.sslip.io` adresi ve otomatik HTTPS sertifikası (Caddy) kurar, `.env`'ye `WEBAPP_URL` ekler.
Sonra Telegram'da botun sol altındaki **Panel** butonuna veya `/panel` komutuna dokun. Panele sadece `ADMIN_IDS`'teki kişiler erişebilir.

### 🎛 Hesap yönetimi (profil ve paylaşım)
Panel → **Hesaplar** → hesaba dokun → **Profili ve paylaşımları yönet**:
- **Profil:** profil fotoğrafı, ad soyad, biyografi, bağlantı
- **Hikaye:** fotoğraf/video (en fazla 60 sn), üstüne yazı (üst/orta/alt, 3 stil), bağlantı çıkartması,
  tek dokunuşla mevcut ya da yeni bir **öne çıkana** ekleme
- **Reels:** video (en fazla 3 dk), açıklama, isteğe bağlı kapak resmi
- **Gönderi:** fotoğraf + açıklama

Videolar sunucuda otomatik olarak Instagram'ın istediği formata (H.264 MP4, hikaye için 9:16) çevrilir.
Paylaşım bitince Telegram'dan bildirim gelir; panel kapansa bile işlem sürer.

## ⚠️ Önemli uyarılar
- Bu bot Instagram'ın resmi olmayan API'sini (instagrapi) kullanır. Otomatik yorum Instagram kurallarına aykırıdır; **hesabın kısıtlanabilir veya kapanabilir**. Mümkünse ana hesabın yerine yedek bir hesap kullan.
- Riski azaltmak için: aralığı çok düşük tutma (≥10 dk), çok hesap ekleme, günlük limiti düşük tut, yorum havuzuna **birbirinden farklı birçok yorum** ekle (aynı yorumu tekrar tekrar atmak spam algılanır).
- Instagram "Lütfen bekle / işlem engellendi" derse bot kendini 1 saat otomatik durdurur ve sana haber verir.
- Bot gerçek zamanlı değil; "anında" demek, kontrol aralığına göre birkaç dakika içinde demek.
