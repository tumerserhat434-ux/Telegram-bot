# 📸 Instagram Post Yorum Botu (Telegram ile yönetim)

Instagram hesaplarının **takip ettiği kişileri** gezer, yeni **post** (fotoğraf / carousel) atan olursa
yorum yapar. Her şeyi telefondan Telegram botu ve butonlu panel ile yönetirsin.

## Nasıl çalışır?
1. Panelden yorum atacak Instagram hesaplarını (3-5 tane, her birine ayrı proxy) eklersin.
2. Bot her hesabın **takip ettiği kişileri Instagram'dan otomatik çeker** (12 saatte bir yeniler).
3. Her hesap kendi listesini gezer: önce **ana akışı** yeniler, sonra **profillere tek tek** bakar.
4. Yeni post bulununca kuyruğa girer. **Her posta tek hesap yorum atar.**
5. Aynı kişiyi birden fazla hesap takip ediyorsa **sıra döner**: 1. postu A, 2. postu B, 3. postu C...
   Sırası gelen hesap dinlenmedeyse veya limiti dolduysa sıradaki hesap atar.
6. **Saatlik limit hesap başınadır** (örn. 8) ve saate yayılır: yaklaşık 7,5 dakikada bir, rastgele kaydırmalı.
7. Her hesap **3 saat çalışır, 1 saat dinlenir.** Dinlenmeler hesaplar arasında kaydırılır, hepsi aynı anda dinlenmez.
8. Kuyrukta **1 saat** içinde yorumlanamayan post düşer. Arka arkaya post atan kişinin **1 saatte en fazla 2 postuna** yorum atılır.
9. Sadece bot başladıktan SONRA atılan postlara yorum yapılır. **Reels'e yorum yapılmaz.**
10. Instagram bir hesabı kısıtlarsa o hesap 1 saat dinlenir, sonra **otomatik olarak daha yavaş** tarar.

Bu sürelerin hepsi panelin **Ayarlar** sekmesinden değiştirilebilir.

## Kaynak profiller ve takip etmeden yorum
- **Hesaplar → Kaynak profiller** bölümüne bir profil adı yaz. Bot o profilin **takip ettiği** kişileri çeker
  (12 saatte bir yeniler), içlerinden **gizli olmayanları** tüm hesaplar paylaşarak tarar.
- **Gizli olmayan** bir profilin postuna, onu takip etmeyen hesaplar da yorum atabilir. Sıra yine döner.
  Gizli profillerin postlarına sadece onları takip eden hesaplar yorum atar.
- **Yeni eklenen hesaplar kendi takiplerini taramaz.** Sadece kaynak profilleri tarar ve yorum atar.
  Açmak için hesap kartında **Kendi takiplerini tara** anahtarını aç. (Önceden ekli hesaplarda açıktır.)

## Hesap hazırlama (yeni hesaplar için)
Kendi açtığın hesabı panele ekle, **Hesaplar → Hesap hazırla** bölümünden:
- Profil fotoğrafı, ad soyad, biyografi, gizli profil ve yeni kullanıcı adı (boş bırakılan değişmez)
- **Takipleri kopyalanacak hesap**: bot o hesabın takip ettiği herkesi yavaş yavaş takip eder
- **Kaç saate yay / Günde en fazla**: takip hızı (yeni hesapta günde 100-150 önerilir)
- **Yoruma başla**: bu kadar kişiyi takip edince hesap yorum görevine de katılır, takip etmeye devam eder

## Hesabı bekletme
Hesap kartına dokun → **Beklet**: 24 sa / 48 sa / 3 gün / 7 gün / Süresiz. Hesap bağlı kalır ama tarama, yorum,
takip, paylaşım hiçbir işlem yapmaz (yeni proxy/IP'ye alıştırmak için). Süre dolunca kendiliğinden çalışmaya başlar.

## Reels modu

Hesabın detayındaki **🎬 Reels modu** butonu açılınca o hesap sadece **kendi takip ettiği** kişilerin
**yeni attığı reels videolarına** yorum atar (kuyruk süresi ve saatlik limitler aynı). Kaynak profil
postlarına ve normal postlara yorum atmaz. Kapalıyken her şey eskisi gibi çalışır.
Reels'lere atılacak yorumlar ayrıdır: **Yorumlar → 🎬 Reels modu** sekmesine eklenir. Bu havuz boşsa reels'lere yorum atılmaz ve bot uyarır.
Reels modu hesaplarının ayarları da ayrıdır: **Ayarlar → 🎬 Reels modu** (saatlik limit, kuyruk süresi, kişi başı limit, çalışma/dinlenme, tarama hızı). Ayarlanmayan değerler normal ayarlarla aynı kalır.

## Gönderi / hikaye paylaşma
**Hesaplar → Gönderi / hikaye paylaş** bölümünden hesapları seç, fotoğraf yükle:
- **Hikaye**: üstüne yazı ve bağlantı (link çıkartması) eklenebilir. Fotoğraf 9:16'ya otomatik yerleştirilir.
- **Gönderi**: açıklamalı fotoğraf gönderisi.
- Birden çok hesapta paylaşımlar birkaç dakika arayla yapılır, her hesabın fotoğrafı çok az farklılaştırılır.
- Hesap hazırlarken gizlilik için **Gizli / Herkese açık / Değiştirme** seçilebilir.
- **Tıklamaları bot saysın** açıkken hikayeye sunucunun kısa adresi (`.../l/xxxx`) konur; tıklayan kişi hemen
  gerçek linke yönlenir, tıklama sayısı ve kaç farklı kişi tıkladığı panelde görünür (Instagram'ın link kontrol botları sayılmaz).
- Paylaşılan hikayeye basıp bir ad yazınca hikaye o adlı **öne çıkana** eklenir; o adda öne çıkan yoksa yenisi açılır.

## 📱 Telefon modu (deneme)
Hesap, API yerine sunucudaki **kendi Android telefonundan** (Docker içinde redroid) gerçek Instagram
uygulamasıyla çalışır. Her telefonun kendi cihaz modeli vardır; bütün internet trafiği hesabın proxy'sinden
çıkar (DNS dahil), proxy çökerse telefon internetsiz kalır, sunucu IP'si hiç görünmez.

- Kurulum (bir kere): `bash deploy/setup_phones.sh` (Docker, adb, binder modülü, imajlar). Sunucu KVM/ESXi gibi
  tam sanal makine olmalı; her telefon ~2-3 GB RAM ister.
- Panel → hesap → **📱 Telefon modu** (hesapta proxy olmalı, mobil proxy önerilir).
- İlk sefer: **📱 Ekranı aç** → **📦 Instagram APK yükle** (sunucu x86_64 ise Instagram'ın x86_64 sürümü).
- Instagram'a girişi canlı ekrandan **sen yaparsın** (dokun, kaydır, "Yaz" kutusu). Bitince **✅ Girdim**.
- Telefondan, ekrana dokunarak yaptıkları: **yorum**, **takip etme**, **hesap hazırlama** (profil fotoğrafı, ad,
  biyografi, kullanıcı adı, gizli/açık hesap) ve **gönderi / hikaye paylaşma** (hikayeye gerçek bağlantı çıkartması).
- Telefon hesabı kendisi taramaz. Hazırlamadaki takip listesini API ile bağlı başka bir hesap okur (sadece okuma).
- Telefonda yapılmayanlar: profesyonel hesaba geçiş, paylaşım istatistiği, paylaşımı silme / öne çıkarma
  (bunları **📱 Ekranı aç**'tan elle yap). Ekranı elle kullanırken bot o telefona 90 sn dokunmaz.
- Telefon modunu kapatınca telefon kaldırılır ama verisi (`data/phones/`) saklanır; tekrar açınca giriş durur.

### Android emülatörü (önerilen, KVM'li sunucu)
Sunucuda `/dev/kvm` varsa (nested sanallaştırma açık) telefonlar redroid yerine **Android Studio emülatörü**yle
açılır: Google Play hizmetli Android 13, ekransız. Kurulum (bir kere):
```bash
cd ~/postbot && git pull && bash deploy/setup_emulator.sh
```
- Kurulunca bot yeni telefonları otomatik emülatörle açar (`PHONE_BACKEND=redroid` ile eskisine dönülür).
- Her yeni telefonda gereksiz uygulamalar (YouTube, Gmail, Haritalar, Chrome…) **kapatılır** (silinmez,
  📱 Ekran → ↩️ Geri aç). Instagram Play Store'dan değil, panelden yüklenen **APK**'dan kurulur.
- **📱 Telefonla ekle:** Hesaplar'da sadece proxy'yi yaz → **📱 Telefonla ekle**. Telefon açılır, 📱 Ekran'dan
  Instagram'a kendin girersin, **✅ Girdim** deyince bot kullanıcı adını telefondan okuyup hesaba verir.
  Okuyamazsa 📱 Ekran → **🔎 Kullanıcı adını telefondan al** ya da yazı kutusuna adı yazıp **✏️ Kutudaki adı ver**.
- Her telefon ayrı Linux kullanıcısıyla çalışır; iptables o kullanıcının tüm trafiğini hesabın proxy'sine
  zorlar (UDP/IPv6 engelli). Telefonlar bottan ayrı çalışır (`systemctl status pb-emu<no>`), bot güncellenince kapanmaz.
- Redroid (Docker) telefon da aynı sunucuda kullanılabilir: `bash deploy/setup_phones.sh` çalıştır, panelde **🤖 Telefonla ekle (redroid)**. Redroid telefon 4 GB RAM, 540 px ekran, 30 fps (`PHONE_MEM`, `PHONE_WIDTH`, `PHONE_FPS`).
- Telefon başına 4 GB RAM, 4 çekirdek, 540 px ekran (`.env`: `PHONE_EMU_RAM`, `PHONE_EMU_CORES`, `PHONE_EMU_WIDTH`). Verisi: `/var/lib/postbot-phones/`.
- Play Store'lu Android uygulama verisine erişim vermediği için **🔑 Oturumu al** emülatörde çalışmaz.
- Kayıt: `journalctl -u pb-emu<no> -n 50` · Proxy köprüsü: `journalctl -u pb-gost<no> -n 50`

## Sunucu taşıma
Eski sunucuda:
```bash
systemctl stop postbot && systemctl disable postbot
cd ~/postbot && tar czf /root/postbot-yedek.tgz --exclude=data/phones/data data .env
scp /root/postbot-yedek.tgz root@YENI_SUNUCU_IP:/root/
```
Yeni sunucuda (Ubuntu 22.04):
```bash
apt-get update && apt-get install -y git
git clone -b claude/kind-brown-g15m2h https://github.com/tumerserhat434-ux/Telegram-bot.git ~/postbot
cd ~/postbot && tar xzf /root/postbot-yedek.tgz
bash deploy/install.sh && bash deploy/setup_webapp.sh
bash deploy/setup_emulator.sh   # KVM varsa (yoksa: bash deploy/setup_phones.sh)
```
Eski sunucuda bot **kapalı kalmalı** (aynı token ile iki bot çakışır, hesaplar iki yerden girmiş olur).

## Kurulum (VPS — Ubuntu 22.04 / 24.04)

### 1) Telegram botu oluştur
- Telegram'da **@BotFather** → `/newbot` → **token**'ı kopyala.
- **@userinfobot**'a yazıp kendi **Telegram ID**'ni öğren.

### 2) Sunucuya kur (root olarak)
```bash
git clone -b claude/kind-brown-g15m2h https://github.com/tumerserhat434-ux/Telegram-bot.git postbot
cd postbot
bash deploy/install.sh
```
Gerekirse Python 3.11'i kendisi kurar (Ubuntu 22.04'te 3.10 var). Token'ı ve Telegram ID'ni sorar, botu 7/24 çalışan bir servis (`postbot`) olarak başlatır.

### 3) Butonlu paneli aç
```bash
bash deploy/setup_webapp.sh
```
Alan adı gerekmez; ücretsiz `IP.sslip.io` adresi ve otomatik HTTPS kullanılır.
VPS panelinde **80 ve 443** portları açık olmalı. Sonra Telegram'da bota `/panel` yaz.

### Faydalı komutlar (sunucuda)
| Komut | Ne yapar |
|---|---|
| `journalctl -u postbot -f` | Canlı loglar |
| `systemctl restart postbot` | Botu yeniden başlat |
| `git pull && systemctl restart postbot` | Güncelle |

## Telegram komutları
| Komut | Ne yapar |
|---|---|
| `/panel` | Kontrol paneli |
| `/hesapekle kullanici sifre [proxy]` | Instagram hesabı ekle (mesaj güvenlik için silinir) |
| `/hesapsil kullanici` | Hesabı sil |
| `/hesaplar` | Hesapların durumu |
| `/proxytest [kullanici veya proxy]` | Proxy testi (IP, ülke, hız, Instagram erişimi) |
| `/yenile [kullanici]` | Takip listesini yeniden çek |
| `/yorumekle Harika 🔥` | Yorum havuzuna ekle (her satır ayrı yorum) |
| `/yorumlar` · `/yorumsil 2` | Havuzu gör / sil |
| `/limit 8` | Hesap başına saatlik yorum limiti |
| `/mola 180 60` | 180 dk çalış, 60 dk dinlen |
| `/baslat` · `/durdur` | Botu aç / kapat |
| `/durum` · `/kuyruk` · `/son` | Durum / bekleyen postlar / son yorumlar |
| `/giris [kullanici]` · `/kod [kullanici] 123456` | Yeniden giriş / doğrulama kodu |

Proxy biçimleri: `ip:port:kullanici:sifre`, `kullanici:sifre@ip:port`, `http://...`, `socks5://...`

## Güvenli kullanım
- Ana hesabını değil, **yedek hesapları** kullan.
- Her hesaba **ayrı proxy** ver (mobil veya residential en iyisi). Panelden **Test** ile kontrol et.
- Yorum havuzuna **20+ farklı yorum** ekle.
- Instagram otomatik yorumu kurallarına aykırı sayar. Limitleri yüksek tutmak hesabın kısıtlanma riskini artırır.
