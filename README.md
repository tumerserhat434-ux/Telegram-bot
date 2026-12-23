# 🎬 Reels Zamanlayıcı (Telegram botu + Mini App)

Reels videolarını ve açıklamalarını **sen eklersin**. Bot, hesabının en iyi
saatlerini analiz eder ve videoyu o saatte, yoğunluk başlamadan birkaç dakika
önce **kendisi paylaşır**. Her şey telefondan, Telegram paneliyle yönetilir.

## Özellikler
- **Otomatik paylaşım:** İlk 7 gün günde 3 Reels, sonra günde 4 (panelden değişir)
- **Saat analizi:** Her video 1., 3., 6., 24. ve 48. saatte ölçülür. Bot hangi saatin daha iyi
  gittiğini öğrenir ve paylaşımları oraya kaydırır (ayrıntı aşağıda).
- **Trend müzik:** Paylaşmadan önce videoya Instagram'ın güncel Türkiye trend listesinden şarkı eklenir
  (ya da panelden kendin seçersin, arayıp dinleyebilirsin). Şarkı Instagram'ın kendi müzik kütüphanesinden
  işaretlenir, Reels'in altında adı görünür. Videonun kendi sesi %0 / 30 / 60 / 100 kısılabilir.
  Görüntü yeniden kodlanmaz, kalite bozulmaz. Şarkı inmezse video müziksiz atılır, slot kaçmaz.
- **60 efekt:** 20 görünüm (Sinematik, Vintage, Altın saat, Siyah beyaz, Neon...) × 3 doku (sade, film greni, vinyet).
  Panelde videonun kendi kapağıyla önizlemeli galeri var.
- **@kullanıcıadı filigranı (varsayılan açık):** Videonu çalan kişi senin adını da taşımak zorunda kalır.
  "Hareketli" seçenekte yazı 4 saniyede bir yer değiştirir, tek köşe kırpılarak silinemez.
  Efekt ve filigran paylaşım saatinden önce (6 saat içinde) arka planda hazırlanır, paylaşım gecikmez.
- **Saati kendin seç:** video eklerken ya da düzenlerken "🕐 Ben seçeyim" de, gün/saat/dakika ver,
  bot tam o dakikada atar (Türkiye saati). Seçmezsen analiz en iyi saati bulur.
- **Hesap yönetimi:** profil resmi, ad, biyografi, bağlantı, hikaye paylaşma (hikayeye bağlantı
  çıkartması eklenebilir), profesyonel hesaba geçiş (dijital içerik üreticisi / işletme),
  hesabı gizli ya da herkese açık yapma
- **Telegram'dan efekt + filigran:** bota video at → "✨ Efekt + filigran" seç → kullanıcı adını yaz;
  bot 60 efektten rastgele birini ve @kullanıcıadı filigranını ekleyip videoyu geri gönderir
  ("🎲 Başka efekt" ile tekrar). Kısayol: videonun açıklamasına sadece `@kullaniciadi` yaz.
- **Kapak fotoğrafı:** video eklerken ya da düzenlerken kendi fotoğrafını kapak yap (videonun oranına
  ortadan kırpılır) ya da videodan istediğin saniyedeki kareyi seç.
- **Kullanıcı adı değiştirme:** hesap menüsünden; bottaki sıra, istatistik ve hikayeler yeni ada taşınır.
- **Hikaye editörü:** dosyayı seçince 9:16 önizleme açılır; yazı (üst / orta / alt, 3 stil) ve bağlantı
  butonu (üst / orta / alt, istersen kendi yazınla) eklenir, "Paylaş"a basınca hemen paylaşılır.
  Buton görsele basılır, Instagram aynı yere tıklanabilir bağlantıyı koyar. (Emoji yazıya basılamaz.)
- **Hikaye izlenmeleri:** paylaşılan her hikayenin kaç kişi gördüğü, beğeni ve görenlerin listesi
  panelde görünür; 30 dakikada bir güncellenir, 24. saatte Telegram'a özet gelir.
- **Tek proxy:** bütün hesaplar için tek bir Türkiye proxy'si. Test butonu IP'yi, ülkeyi,
  hızı, IP'nin sabit olup olmadığını ve Instagram erişimini gösterir.
- **Birden çok hesap:** hesaplar aynı anda işlem yapmaz, paylaşımlar arasında en az 25 dk olur.
- Video Telegram'dan (20 MB'a kadar) ya da panelden (1 GB'a kadar) eklenir.
- **Sessionid ile giriş:** hesap eklerken "🍪 Sessionid ile" seç, tarayıcıdaki `sessionid` çerezini yapıştır
  (Chrome → F12 → Application → Cookies → instagram.com → sessionid). Şifre isteğe bağlı; yazarsan
  sessionid'nin süresi dolunca bot şifreyle girer. Hesap menüsünden yeni sessionid de girilebilir.
- Doğrulama kodu (SMS, e-posta, 2FA) gerekirse bot Telegram'dan haber verir, kodu panelden girersin.
- Şifreler sunucuda şifreli saklanır, oturum kaydedilir (her seferinde baştan giriş yapmaz).

## Analiz nasıl çalışıyor?
1. **Puan:** `ln(1 + izlenme) + 4 × etkileşim oranı`. Etkileşim oranı = (beğeni + 2×yorum + 3×kaydetme + 4×paylaşım) / izlenme.
2. **Adil karşılaştırma:** Hesap büyüdükçe bütün videolar daha çok izlenir. Bu yüzden her video,
   aynı dönemdeki komşu videolarının ortancasıyla karşılaştırılır.
3. **Saat dilimleri:** Gün 24 dilime bölünür, hafta içi ve hafta sonu ayrı tutulur.
   Başlangıçta Türkiye'nin Reels yoğunluk eğrisi kullanılır. Veri geldikçe hesabın kendi
   sonuçları ağır basar. Yakın saatler (±2 saat) birbirine bilgi verir.
4. **Keşif ve kullanım (Thompson örneklemesi):** Az denenmiş saatler ara ara denenir (panelde 🧪 ile işaretli).
   Yaklaşık 30 videodan sonra bot en iyi saatlere yerleşir.
5. **Dakika:** Video yoğun saatin başından 6-20 dakika önce atılır. Böylece ilk saat, yani
   algoritmanın en çok baktığı zaman, tam yoğunluğa denk gelir.

## Müzik nasıl seçiliyor?
- **🔥 Trend (varsayılan):** Paylaşım anında Instagram'ın trend listesi okunur. Hesaplar Türkiye ayarlı olduğu için
  liste Türkiye trendleridir. Liste 6 saatte bir yenilenir. İlk 15 şarkıdan, o hesabın son 7 günde kullanmadığı
  biri seçilir. Böylece her video farklı bir trend sesle çıkar.
- **🎵 Şarkı seç:** Panelde trend listesi ve arama var, ▶ ile dinleyip seçersin.
- **🔇 Müziksiz:** Videonun kendi sesiyle atılır.
- Ayarlar'dan "yeni videolara trend müzik" açılıp kapatılabilir (Telegram'dan atılan videolar da buna uyar).

## Kurulum (VPS, Ubuntu)
1. Telegram'da **@BotFather** ile `/newbot` yap ve **yeni** bir bot oluştur. Token'ı kopyala.
2. **@userinfobot**'a yazıp Telegram ID'ni öğren.
3. Sunucuda şu komutları çalıştır:
```bash
git clone -b claude/eager-darwin-jq31d5 https://github.com/tumerserhat434-ux/Telegram-bot.git reelsplanner
cd reelsplanner
bash deploy/install.sh     # token ve ID'yi sorar, gerisini kendisi kurar
```
Kurulum ffmpeg, Python ortamı, `reelsplanner` servisi ve HTTPS panelini kurar.
Eski botlarla aynı sunucuda çalışabilir: ayrı port (8090), ayrı adres, eski Caddy ayarlarına dokunmaz.

4. Telegram'da yeni bota `/start` yaz, **Panel** butonuna dokun.

**Güncelleme:** `cd ~/reelsplanner && git pull && systemctl restart reelsplanner`
**Loglar:** `journalctl -u reelsplanner -f`

## İlk kullanım
1. **Ayarlar → Proxy:** Türkiye proxy'sini yaz, **Test** et (🇹🇷 Türkiye ✓ ve IP sabit ✓ görmelisin), kaydet.
2. **Hesaplar → Hesap ekle:** kullanıcı adı, şifre ve "ilk paylaşım kaç saat sonra" (yeni hesapta 24).
3. Hesaba dokun: profil resmi, biyografi, **İçerik üreticisi** hesabına geçiş. Hesap gizliyse herkese açık yap.
4. **Videolar:** videoları ve açıklamaları ekle. Bot saatlerini kendisi verir.

> 💡 Yeni açılmış hesapları ilk gün **telefonundan kendin** normal kullan: birkaç Reels izle, birkaç kişiyi takip et, profili doldur.
> Botu ondan sonra bağla. Proxy'yi sık değiştirme, aynı videoyu birden fazla hesaba atma.

## Komutlar
| Komut | Ne yapar |
|---|---|
| `/panel` | Kontrol paneli |
| `/sira` | Sıradaki videolar ve saatleri |
| `/durum` | Hesapların durumu |
| `/baslat` · `/durdur` | Otomatik paylaşımı aç/kapat |
| `/kod kullanici 123456` | Instagram doğrulama kodu |
| *video gönder* | Açıklamasıyla (video altı yazısı) sıraya ekler |

## Dosyalar
- `bot/main.py`: Telegram botu
- `bot/engine.py`: zamanlayıcı (giriş, plan, paylaşım, istatistik)
- `bot/analysis.py`: saat analizi
- `bot/insta.py`: Instagram işlemleri (instagrapi)
- `bot/web.py` + `bot/webapp/index.html`: Mini App paneli
- `data/`: veritabanı, oturumlar, videolar (git'e girmez)
