# 🐦 X (Twitter) Yanıt Botu (Telegram ile Yönetim)

Listeye eklediğin X hesaplarını sürekli izler, **yeni bir tweet attıklarında kendi X hesabından
yanıt verir** ve sana Telegram'dan haber verir. Instagram Reels yorum botuyla aynı mantık:
her şey telefondan, Telegram botu ve Mini App paneliyle yönetilir.

## Nasıl çalışır?
1. Panelden **X hesabını** bağlarsın (çerezle ya da şifreyle). Tek hesap kullanılır.
2. **Takip listesine** hesap eklersin. Bot bu hesapları X'te senin hesabında **gizli bir listeye**
   ekler (kimseye bildirim gitmez, kimse göremez). Her turda listenin akışı **tek istekle** okunur.
   Bu yüzden 5 hesap da takip etsen 50 hesap da etsen X'e giden istek sayısı aynı kalır.
3. Yeni tweet bulununca bot **rastgele 20-90 sn bekler**, isteğe bağlı tweeti **beğenir**,
   havuzdan bir yanıt seçip **yanıtlar**.
4. Sadece hedef listeye eklendikten **sonra** atılan ve **en fazla 60 dk eski** tweetlere yanıt verilir.
   Retweetlere hiç, hedefin başkasına yazdığı yanıtlara (varsayılan olarak) yanıt verilmez.
5. Yanıtlar arası en az 90 sn, 24 saatte en fazla 30 yanıt (panelden değişir).
6. X "çok istek" (429) derse bot mola verir, X'in söylediği süre bitince kendisi devam eder.
   Hesap kilitlenir ya da çerez geçersiz olursa durur ve sana ne yapacağını yazar.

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

**Güncelleme:** `cd ~/xbot && git pull && bash deploy/install.sh`
**Loglar:** `journalctl -u xbot -f` (ya da Telegram'da `/log`)

## İlk kullanım
1. **Ayarlar → Proxy** (isteğe bağlı): Türkiye proxy'sini yaz, **Test et**, kaydet.
2. **Ayarlar → X hesabı**: çerezle giriş yap (aşağıda). "✅ X hesabına bağlandı" mesajı gelir.
3. **Yanıtlar**: en az 15-20 **birbirinden farklı** yanıt ekle. `{ad}` tweet sahibinin adına,
   `{kullanici}` @kullanıcı adına dönüşür. Örnek: `Çok doğru söylemişsin {ad} 👏`
4. **Takip**: hesapları ekle (`ali veli` ya da `x.com/ali` linki).

### Çerezle giriş (önerilen)
X, sunucu IP'lerinden şifreyle girişi çoğunlukla engeller. Çerezle giriş bunu atlar:
1. Bilgisayarda Chrome ile **x.com**'a bot için kullanacağın hesapla giriş yap.
2. `F12` → **Application** → sol tarafta **Cookies** → `https://x.com`
3. `auth_token` ve `ct0` satırlarının **Value** değerlerini kopyala.
4. Panel → Ayarlar → X hesabı → **Çerezle** → yapıştır → **Kaydet ve giriş yap**.
   (Ya da Telegram'da `/cerez AUTH_TOKEN CT0` yaz, bot mesajını hemen siler.)
5. Tarayıcıda X'ten **çıkış yapma**: çıkış yaparsan bu çerez geçersiz olur. Pencereyi kapatman yeterli.

Telefondan yapmak istersen: Android'de **Kiwi Browser** + "Cookie-Editor" eklentisi.

## Telegram komutları
| Komut | Ne yapar |
|---|---|
| `/panel` | Kontrol paneli |
| `/ekle ali veli` · `/sil ali` · `/liste` | Takip listesi |
| `/yanitekle Harika {ad} 🔥` | Yanıt ekle (her satır ayrı yanıt) |
| `/yanitlar` · `/yanitsil 3` | Yanıt havuzu |
| `/aralik 2` · `/limit 30` | Kontrol aralığı (dk) · günlük yanıt limiti |
| `/baslat` · `/durdur` · `/kontrol` | Aç / kapat / şimdi kontrol et |
| `/durum` · `/son` | Durum / son yanıtlar |
| `/cerez auth_token ct0` · `/giris` | X girişi |
| `/log` | Sunucudaki son kayıtlar |

## ⚠️ Önemli uyarılar
- Bot X'in resmi olmayan arayüzünü (**twikit**) kullanır. Otomatik yanıt X kurallarına aykırıdır:
  hesabın **kilitlenebilir, yanıtları gizlenebilir ya da askıya alınabilir**. Ana hesabın yerine yedek bir hesap kullan.
- Riski azaltmak için: günlük limiti düşük tut (yeni hesapta 15-20), yanıt havuzunu kalabalık ve çeşitli tut,
  aynı kişiye sürekli yanıt atma, bekleme sürelerini çok kısaltma.
- X bir yanıtı "otomatik/spam" sayarsa (hata 226) bot 6 saat yanıt atmayı bırakır ve haber verir.
- Hesap kilitlenirse x.com'a girip doğrulamayı yap, sonra panelden **Yeniden giriş**'e bas.
- X, twikit'in kullandığı arayüzü zaman zaman değiştirir. Bot bir gün giriş/okuma hatası verirse
  `cd ~/xbot && .venv/bin/pip install -U twikit && systemctl restart xbot` ile güncelle.

## Dosyalar
- `bot/main.py`: Telegram botu
- `bot/engine.py`: tarama ve yanıt motoru
- `bot/xclient.py`: X işlemleri (twikit)
- `bot/web.py` + `bot/webapp/index.html`: Mini App paneli
- `data/`: veritabanı, X oturumu, şifreleme anahtarı (git'e girmez)
