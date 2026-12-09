# 🐦 X (Twitter) Yanıt Botu (Telegram ile Yönetim)

Listeye eklediğin X hesaplarını sürekli izler, **yeni bir tweet attıklarında kendi X hesabından
yanıt verir** ve sana Telegram'dan haber verir. Instagram Reels yorum botuyla aynı mantık:
her şey telefondan, Telegram botu ve Mini App paneliyle yönetilir.

## Nasıl çalışır?
1. Panelden **X hesaplarını** bağlarsın (çerezle ya da şifreyle, her biri kendi proxy'siyle).
   Otomatik yanıtları **seçtiğin tek hesap** atar (Takip sekmesi → Yanıt atan hesap).
2. **Takip listesine** hesap adlarını sen yazarsın (senin X'te kimi takip ettiğinin önemi yok).
3. Bot hesaplara **tek tek** bakar: 1. hesaba bakar, **5 sn** bekler, 2. hesaba bakar… Liste bitince hemen baştan başlar.
4. Bir hesap yeni tweet atmışsa **beklemeden** (isteğe bağlı önce beğenip) havuzdan bir yanıtla yanıtlar
   ve sana Telegram'dan haber verir.
5. Sadece hesap listeye eklendikten **sonra** atılan ve **en fazla 60 dk eski** tweetlere yanıt verilir.
   Retweetlere hiç, hedefin başkasına yazdığı yanıtlara (varsayılan olarak) yanıt verilmez.
6. 24 saatte en fazla 30 yanıt, iki yanıt arası en az 5 sn (hepsi panelden değişir).

### X okuma sınırı (önemli)
X, bir hesabın başka hesapların tweetlerini okumasını sınırlar (yaklaşık **15 dakikada 50 hesap kontrolü**).
5 sn arayla bakınca bu sınır ~4 dakikada dolar; bot o zaman taramaya ~10-15 dk ara verir
(yanıt atma devam eder) ve sana Telegram'dan haber verir. Bunun için iki seçenek var:
- **Bekleme süresini artır:** hesaplar arası ~18-20 sn ile sınıra pek takılmaz (100 hesapta her hesaba ~30 dk'da bir bakılır).
- **"Hesaplara tek tek bak"ı kapat (liste modu):** bot hesapları senin X hesabında **gizli bir listeye** ekler
  (kimse göremez, bildirim gitmez) ve tüm hesapların tweetlerini **tek istekle** okur, 10 sn'de bir.
  100 hesap için en hızlı yol budur.

## 👥 Çoklu hesap ve proxy
- Panel → **Ayarlar** → **+ Hesap ekle**: kullanıcı adı + şifre (ya da çerez) ve **o hesaba özel proxy**.
- **Aynı proxy iki hesaba girilemez** (yazılış farklı olsa bile aynı IP:port + kullanıcı yakalanır).
  İki hesap proxy'siz eklenirse uyarı verir: ikisi de sunucunun IP'sinden bağlanır.
- Her hesabın kendi oturumu, girişi, molası, planlı tweet sırası, saat analizi ve profili vardır.
  Bir hesap kod isterse Telegram'a `[@hesap] 📧 ...` diye yazar; tek hesap bekliyorsa `/kod 123456`,
  birden fazla bekliyorsa `/kod @hesap 123456`.
- Listeden hesaba dokun: yeniden giriş, bilgileri değiştir, proxy değiştir/test et, kaldır ve profil düzenleme.
- Eski tek hesaplı kurulumdan güncellersen mevcut hesabın, oturumun ve tweetlerin otomatik olarak **Hesap 1**'e taşınır.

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
Panel → **Ayarlar** → hesaba dokun → **Profil**: profil fotoğrafı, kapak fotoğrafı, ad, kullanıcı adı, biyografi, konum ve bağlantı.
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
1. **Ayarlar → + Hesap ekle**: kullanıcı adı, şifre ve proxy'yi yaz (proxy'yi **Test et**), kod isterse `/kod 123456` (aşağıda). "✅ X hesabına bağlandı" mesajı gelir. Diğer hesaplar için tekrarla.
2. **Takip → Yanıt atan hesap**: yanıtları hangi hesabın atacağını seç.
3. **Yanıtlar**: en az 15-20 **birbirinden farklı** yanıt ekle. `{ad}` tweet sahibinin adına,
   `{kullanici}` @kullanıcı adına dönüşür. Örnek: `Çok doğru söylemişsin {ad} 👏`
4. **Takip**: hesapları ekle (`ali veli` ya da `x.com/ali` linki).

### Kullanıcı adı + şifre ile giriş
1. Panel → Ayarlar → **+ Hesap ekle** → **Kullanıcı adı + şifre**.
2. Kullanıcı adı, e-posta (ya da telefon) ve şifreyi yaz → **Kaydet ve giriş yap**.
3. X **e-posta kodu** ya da **2FA kodu** isterse bot Telegram'dan yazar:
   `📧 X e-posta/SMS doğrulama kodu istiyor`. Kodu `/kod 123456` ile gönder
   (ya da panelin üstünde çıkan kutuya yaz). 15 dakika içinde girmen lazım.
4. Bağlanınca "✅ X hesabına bağlandı" mesajı gelir. Oturum kaydedilir, her açılışta tekrar kod istemez.

> 💡 2FA gizli anahtarını (Google Authenticator kurulurken verilen uzun kod) girersen 2FA kodu otomatik üretilir.
> X bulmaca (captcha) isterse ya da girişe hiç izin vermezse telefondan bir kere x.com'a gir, olmazsa çerezle giriş yap.

### Çerezle giriş (alternatif)
1. Bilgisayarda Chrome ile **x.com**'a giriş yap → `F12` → **Application** → **Cookies** → `https://x.com`
2. `auth_token` ve `ct0` değerlerini kopyala → Panel → Ayarlar → + Hesap ekle → **Çerezle** → yapıştır.
   (Var olan hesap için Telegram'da `/cerez @hesap AUTH_TOKEN CT0`.)
3. Tarayıcıda X'ten **çıkış yapma**, yoksa çerez geçersiz olur.

## Telegram komutları
| Komut | Ne yapar |
|---|---|
| `/panel` | Kontrol paneli |
| `/ekle ali veli` · `/sil ali` · `/liste` | Takip listesi |
| `/yanitekle Harika {ad} 🔥` | Yanıt ekle (her satır ayrı yanıt) |
| `/yanitlar` · `/yanitsil 3` | Yanıt havuzu |
| `/aralik 5` · `/limit 30` | Hesaplar arası bekleme (sn) · günlük yanıt limiti |
| `/baslat` · `/durdur` · `/kontrol` | Aç / kapat / şimdi kontrol et |
| `/durum` · `/son` | Durum / son yanıtlar |
| `/tweet @hesap metin` · 📷 fotoğraf · `/plan` | Planlı tweet ekle / tüm hesapların sırası |
| `/kod [@hesap] 123456` · `/giris [@hesap]` · `/cerez @hesap auth_token ct0` | Doğrulama kodu · yeniden giriş · çerezle giriş |
| `/log` | Sunucudaki son kayıtlar |

## ⚠️ Önemli uyarılar
- Bot X'in resmi olmayan arayüzünü (**twikit**) kullanır. Otomatik yanıt X kurallarına aykırıdır:
  hesabın **kilitlenebilir, yanıtları gizlenebilir ya da askıya alınabilir**. Ana hesabın yerine yedek bir hesap kullan.
- Riski azaltmak için: günlük limiti düşük tut (yeni hesapta 15-20), yanıt havuzunu kalabalık ve çeşitli tut,
  aynı kişiye sürekli yanıt atma. Tweet atılır atılmaz gelen yanıtlar X'in spam filtresine daha kolay takılır;
  sorun yaşarsan Ayarlar'dan yanıt öncesi beklemeyi 10-30 sn yap.
- X bir yanıtı "otomatik/spam" sayarsa (hata 226) bot 6 saat yanıt atmayı bırakır ve haber verir.
- Hesap kilitlenirse x.com'a girip doğrulamayı yap, sonra panelden **Yeniden giriş**'e bas.
- X, twikit'in kullandığı arayüzü zaman zaman değiştirir. Bot bir gün giriş/okuma hatası verirse
  `cd ~/xbot && .venv/bin/pip install -U twikit && systemctl restart xbot` ile güncelle.

## Dosyalar
- `bot/main.py`: Telegram botu
- `bot/accounts.py`: hesap havuzu (oturum, proxy, giriş döngüsü)
- `bot/engine.py`: tarama ve yanıt motoru
- `bot/planner.py` + `bot/analysis.py`: planlı tweet ve saat analizi
- `bot/xclient.py`: X işlemleri (twikit)
- `bot/web.py` + `bot/webapp/index.html`: Mini App paneli
- `data/`: veritabanı, X oturumu, şifreleme anahtarı (git'e girmez)
