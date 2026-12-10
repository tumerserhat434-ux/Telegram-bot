# 🐦 X (Twitter) Yanıt Botu (Telegram ile Yönetim)

Listeye eklediğin X hesaplarını sürekli izler, **yeni bir tweet attıklarında kendi X hesabından
Telegram'dan anında haber verir** (yanıt hazır yazılı gelir). Instagram Reels yorum botuyla aynı mantık:
her şey telefondan, Telegram botu ve Mini App paneliyle yönetilir.

## Nasıl çalışır?
Bot **resmi X API**'yi kullanır: şifre, çerez, tarayıcı yok; X hesapları kilitlenme/giriş sorunu yaşamaz.
1. **developer.x.com**'da bir uygulama açarsın, **API Key** ve **API Key Secret**'ı panele girersin (bir kere).
2. Her X hesabı uygulamaya **bir kere PIN ile izin verir** (aşağıda). Bot sadece X'in verdiği izin anahtarını şifreli saklar.
3. **Takip listesine** hesap adlarını yazarsın. Bot seçtiğin hesapla bunlara **tek tek** bakar (aralarında 5 sn).
   Her bakışta sadece son bakıştan sonraki tweetler istenir.
4. Biri yeni tweet atınca Telegram'a **anında bildirim** gelir: havuzdan seçilen yanıt hazır yazılı,
   **✍️ Yanıtla** düğmesine basınca X'te yanıt yazılı açılır, sen gönderirsin (yarı otomatik).
   Ayarlar'da **API ile yanıtı dene** açılırsa bot yanıtı API ile atmayı dener; X izin vermezse bildirim gönderir.
5. Sadece hesap listeye eklendikten **sonra** atılan ve **en fazla 60 dk eski** tweetler bildirilir.
   Retweetler hiç, hedefin başkasına yazdığı yanıtlar (varsayılan olarak) bildirilmez.

### X API kurulumu
1. Geliştirici hesabınla **developer.x.com**'a gir, bir **uygulama (App)** oluştur, hesaba **kredi** yükle.
2. Uygulama → **User authentication settings** → izin türü **Read and write**, uygulama türü **Native App / Web App**.
   Callback URL istenirse herhangi bir adres yazabilirsin (ör. `https://example.com`), bot PIN yöntemini kullanır.
3. **Keys and tokens** → **API Key and Secret** → panelde **Ayarlar → X API anahtarları**'na yapıştır
   (ya da Telegram'da `/api API_KEY API_KEY_SECRET`, mesaj otomatik silinir).
   İzin türünü anahtarları oluşturduktan sonra değiştirdiysen anahtarları yeniden oluştur.

### Hesap bağlama (her hesap için bir kere, ~1 dk)
1. Panel → Ayarlar → **+ Hesap bağla** → **İzin bağlantısını aç** (ya da Telegram'da `/bagla`).
2. Bağlantıyı telefonda **gizli/özel sekmede** aç, o X hesabıyla giriş yap, **Uygulamayı yetkilendir**'e bas.
3. X'in gösterdiği **PIN**'i panele yaz (ya da `/pin 1234567`). Gizli sekmeyi kapatabilirsin; izin sen kaldırana kadar geçerli.
- Telefondaki X uygulamasında bu hesapların açık olması gerekmez. Geliştirici hesabının bota eklenmesi gerekmez.
- İzin biterse (uygulama izni X ayarlarından kaldırılırsa ya da API anahtarları değişirse) bot haber verir:
  hesaba dokun → **Yeniden bağla**.

### Maliyet (kullandıkça öde)
Yaklaşık: tweet ~$0.015, bağlantılı tweet ~$0.20, okunan tweet ~$0.005. Takip taramasında sadece yeni tweetler istenir.
Güncel fiyatlar ve harcama: developer.x.com → Billing. Kredi biterse bot haber verir ve kredi yüklenince kendiliğinden devam eder.

## 🗓 Planlı tweet (en iyi saatte otomatik paylaşım)
- Panel → **Plan**: tweet metnini yaz, istersen **fotoğraf** (en fazla 4) ve **bağlantı** ekle → **Sıraya ekle**.
  Üstteki hesap düğmelerinden hangi hesabın sırası olduğunu seç.
  Telegram'dan da olur: `/tweet @hesap metin` ya da fotoğrafı açıklamasıyla (başında `@hesap`) bota gönder. Tek hesabın varsa `@hesap` gerekmez.
- Bot sıradaki tweetleri **en iyi saatlere** kendisi yerleştirir: günde 4 (panelden 1-20), iki tweet arası en az 2 saat,
  gece 01:00-08:00 arası tweet yok. İstersen bir tweete **kendin saat** seçebilirsin (📌).
- Sırayı ok ile değiştir, ✏️ ile düzenle, ✈️ ile hemen at, 🗑 ile sil.
- **Saat analizi:** her tweetin 1, 3, 6, 24 ve 48. saatteki görüntülenme, beğeni, yanıt, retweet ve yer işareti sayısı ölçülür.
  Başlangıçta Türkiye'nin X kullanım saatleri kullanılır; bot hangi saatin daha iyi gittiğini öğrendikçe tweetleri oraya kaydırır,
  az denenmiş saatleri ara ara dener (🧪). Yaklaşık 30 tweetten sonra en iyi saatlere yerleşir.
  Tweet, yoğun saatin başından 3-15 dk önce atılır. 24. saat sonucu Telegram'a gelir.

## 👤 Profil düzenleme
Panel → **Ayarlar** → hesaba dokun → **Profil**: profil fotoğrafı, kapak fotoğrafı, ad, biyografi, konum ve bağlantı
(kullanıcı adı API ile değiştirilemez, x.com'dan değiştirilir).
Fotoğraflar sunucuya gönderilmeden önce telefonda uygun boyuta getirilir (profil 800×800, kapak 1500×500).

## Kurulum (VPS, Ubuntu)
Instagram botlarınla aynı sunucuya kurulabilir. Ayrı servis (`xbot`), ayrı port (8095) ve
ayrı panel adresi (`x.<ip>.sslip.io`) kullanır, eski botlara ve Caddy ayarlarına dokunmaz.

1. Telegram'da **@BotFather** → `/newbot` ile **yeni** bir bot oluştur, token'ı kopyala.
2. **@userinfobot**'a yazıp Telegram ID'ni öğren.
3. Sunucuda:
```bash
git clone -b claude/cool-keller-la4d3c https://github.com/tumerserhat434-ux/Telegram-bot.git ~/xbot
cd ~/xbot
bash deploy/install.sh     # token ve ID'yi sorar, gerisini kendisi kurar
```
4. Telegram'da yeni bota `/start` yaz, sol alttaki **Panel** butonuna dokun.

**Güncelleme:** `cd ~/xbot && git pull && .venv/bin/pip install -q -r requirements.txt && systemctl restart xbot`
**Loglar:** `journalctl -u xbot -f` (ya da Telegram'da `/log`)

## İlk kullanım
1. **Ayarlar → X API anahtarları**'nı gir, sonra **+ Hesap bağla** ile hesapları bağla (yukarıda).
2. **Takip → Takip eden hesap**: takip listesini hangi hesabın tarayacağını seç.
3. **Yanıtlar**: farklı yanıtlar ekle. `{ad}` tweet sahibinin adına, `{kullanici}` @kullanıcı adına dönüşür.
4. **Takip**: hesapları ekle (`ali veli` ya da `x.com/ali` linki).

## Telegram komutları
| Komut | Ne yapar |
|---|---|
| `/panel` | Kontrol paneli |
| `/ekle ali veli` · `/sil ali` · `/liste` | Takip listesi |
| `/yanitekle Harika {ad} 🔥` | Yanıt ekle (her satır ayrı yanıt) |
| `/yanitlar` · `/yanitsil 3` | Yanıt havuzu |
| `/aralik 5` · `/limit 30` | Hesaplar arası bekleme (sn) · günlük bildirim limiti |
| `/baslat` · `/durdur` · `/kontrol` | Aç / kapat / şimdi kontrol et |
| `/durum` · `/son` | Durum / son bildirimler |
| `/tweet @hesap metin` · 📷 fotoğraf · `/plan` | Planlı tweet ekle / tüm hesapların sırası |
| `/api KEY SECRET` · `/bagla [@hesap]` · `/pin 1234567` | API anahtarları · hesap bağla · PIN |
| `/giris [@hesap]` | Bağlantıyı yenile |
| `/log` | Sunucudaki son kayıtlar |

## ⚠️ Önemli notlar
- X'in otomasyon kurallarına uy: her hesap **farklı içerik** paylaşmalı, aynı tweet birden fazla hesaptan atılmamalı,
  hesaplar birbirinin tweetlerini topluca beğenip/retweetleyip gündem oluşturmamalı.
- X API, bahsedilmediğin tweetlere API ile yanıtı kısıtlayabilir; bu yüzden varsayılan yöntem bildirim + **Yanıtla** düğmesidir.
- Yanıtla düğmesi X'te hangi hesap açıksa onunla gönderir; yanıtı takip eden hesapla göndermek için o hesabın
  açık olduğu tarayıcıda/uygulamada aç.

## Dosyalar
- `bot/main.py`: Telegram botu
- `bot/accounts.py`: hesap havuzu (API izni, PIN ile bağlama, bağlantı döngüsü)
- `bot/engine.py`: tarama ve yanıt motoru
- `bot/planner.py` + `bot/analysis.py`: planlı tweet ve saat analizi
- `bot/xapi.py`: resmi X API istemcisi (OAuth 1.0a)
- `bot/xclient.py`: hesap başına X işlemleri
- `bot/web.py` + `bot/webapp/index.html`: Mini App paneli
- `data/`: veritabanı, şifreleme anahtarı (git'e girmez)
