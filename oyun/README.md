# Çamur Yolu

Çamurlu dağ yollarında tır ve kamyonla yük taşıma simülasyonu. Tarayıcıda çalışır, kurulum istemez: `index.html` dosyasını açman yeterli. Telefonda dik tutsan da oyun yatay görünür.

## Windows sürümü

`masaustu/` oyunu kendi penceresinde, tam ekran açan Windows uygulamasıdır (Electron). Çift ekran kartlı laptopta güçlü kartı seçer, internetsiz çalışır, tek kişiliktir. Kurulum dosyasını `masaustu/paketle.sh` üretir. Yalnız kod değiştiyse `masaustu/guncelle.sh` yarım megabaytlık bir güncelleme dosyası üretir; kayıtlara dokunmaz. F11 pencereye geçirir. Tarayıcıdaki kayıt "Kayıtlı Oyunlar" içindeki taşıma koduyla aktarılır.

Tarayıcıda çok yavaşsa ana menüdeki sarı kutuya ya da Ayarlar, Grafik bölümündeki ekran kartı satırına bak: dahili kart yazıyorsa Windows'un Grafik ayarlarından tarayıcı için "Yüksek performans" seç.

## Nasıl oynanır

Oyun ana menüde, akşam sahasında açılır. İlk girişte nakliye şirketini kurarsın (ad, renk, logo; tabelaya da yazılır), sonra "Oyuna Devam Et" ile yola çıkarsın. Oyundayken Esc ya da sağ üstteki menü düğmesi ana menüye döndürür.

Üst sekmeler: Ana Menü, Garaj (tır ve kamyon galerisi), Görevler, Harita, Şirket, Profil. Bilgisayarda ok tuşlarıyla gezilir, Enter seçer, Esc geri gider; M harita, P profil, F1 yardım. Üç ayrı oyun kaydı tutulur: "Yeni Oyun" boş kayıtta başlar, "Kayıtlı Oyunlar" aralarında geçiş yapar.

1. Menüdeki Görevler'den ya da sağ üstteki tabletten sipariş al. Kartta tonaj ve tırının o yükle rampada ne kadar zorlanacağı yazar. Ağır yük çok kazandırır, güçlü tır rampada zorlanmaz. Tırının sınırını aşan iş kilitli değildir: "Emin misiniz?" diye sorar, istersen alırsın.
2. Paletli işlerde forklifte bin, paletleri dorseye yükle, inip kayışla bağla. Palete yaklaşınca yerde giriş yolu çıkar (yeşil = hizada); "Paleti al", "Dorseye yükle" ve "Paleti buraya indir" düğmeleri işi kendi yapar, elle de sürülebilir. 
   Görev kartında TIR ya da KAMYON yazar. KAMYON görevlerinde yük dökmedir (mıcır, kum, taş, kömür, cevher, toprak, moloz, kil, klinker, talaş, gübre, tuz): kamyonu ekskavatörün yanındaki çizgiye çek, ekskavatöre bin. "Kamyona bir kova yükle" her basışta yığından bir kova alıp kasaya boşaltır; kollarla elle de kazılır. Kovalar kasada düştüğü yere yığılır.
   Ağır yükler (araba kafesi, dozer, ekskavatör, silindir, yakıt tankı, trafo, beton kiriş) mobil vinçle yüklenir; ayrıntısı [aşağıda](#ağır-yük-ve-vinç).
3. Kontağı çevir, el frenini indir, D'ye al ve yola çık.
4. Çamurda diferansiyel kilidini ve 4x4'ü aç.
5. Yolda batağa saplanırsan (çoğu işte 1-2 kez, bazen hiç) in, ön tampondaki tamburdan halatı al, ağaca bağla ya da demir kazık çak, çantadan kumandayı alıp ÇEK'e basılı tut. Çıkınca halatı ve kazığı topla.
6. Yola ağaç devrilmişse (iş başına çoğunlukla iki kez) in, gövdeyi testereyle iki yerden kes, parçaları yol kenarına taşı. İstersen halatı ağacın tepesine bağlayıp kenara da çekebilirsin.
7. Tır kirlenince depo, kasaba, maden ya da gümrükteki yıkama istasyonuna gir. Temiz araçla teslim %5 fazla öder.
8. Varınca kayışları çöz, paletleri yeşil alana indir ya da damperi kaldır.

## Birlikte oynama

Ana menüdeki Çok Oyunculu ya da haritanın yanındaki ekip düğmesi. Oda kur, arkadaşın açık odalardan katılsın (en çok 6 kişi). Herkesin tırı ve siparişi kendine; forkliftler, kepçe, ekskavatör ve damperli kamyon ortak. Arkadaşının yükünü taşıyana sipariş bitince pay gelir; halat arkadaşın tırına bağlanabilir, onun vincini de kumandayla sen çekebilirsin, tırına yolcu binilebilir.

Bağlantı claude.ai sayfasının `room` yeteneğiyle kurulur: yalnız sayfayı claude.ai hesabıyla açan davetliler birbirini görür. Dosyadan açınca oyun tek kişiliktir. Windows sürümü kendi bağlantısını kullanır (aşağıda); sayfayla Windows sürümü birbirini görmez. Kod: `js/ag.js` (başındaki not kuralları anlatır); `tools/oda_taklit.js` bağlantıyı yerelde taklit eder.

### Windows sürümünde oda

Çok Oyunculu ekranında "Yeni oda kur" 7 haneli bir kod verir; arkadaşın kodu yazıp Katıl der. Hesap gerekmez, iki tarafın da aynı sürümü kurması gerekir. Kod: `js/baglanti.js`.

- Buluşma: oyuncular ücretsiz ve herkese açık MQTT sunucularında (EMQX, HiveMQ, Mosquitto, Eclipse) oda kodundan türetilen bir konuda selamlaşır. Dördüne birden bağlanılır, biri çalışsa yeter. Bu sunucular için hizmet sözü yoktur.
- Oyun verisi ve ses WebRTC ile iki bilgisayar arasında doğrudan gider (STUN: Google, Cloudflare). Modem izin vermezse aynı sunuculardan, saniyede en çok 7 paketle geçer.
- Sunuculardan geçen her şey koddan türetilen anahtarla şifrelidir (PBKDF2 + AES-GCM). Doğrudan bağlantıda odadakiler birbirinin IP adresini görebilir; kodu yalnız tanıdığına ver.

### Sesli konuşma

Odadayken Ekip ekranından mikrofonu aç. Varsayılan bas konuş'tur (O tuşu, telefonda Konuş düğmesi); istersen "Hep açık" seç. Yakındaki arkadaşın yan yanaymış gibi, uzaktaki telsizden duyulur; her oyuncu ayrı susturulabilir. İlk açışta claude.ai izin sorar ve sayfa bir kez yenilenir, oyun odana kendisi döner. Claude'un telefon uygulamasında mikrofon verilmez, orada oyunu tarayıcıdan aç. Ses hiçbir yere kaydedilmez. Kod: `js/konus.js` (12 kHz ADPCM, odaya ait ayrı bir `room` üzerinden). Arkadaşların sesi oyun sesinden ayrıdır: Ayarlar, Ses bölümünde iki ayrı ayar vardır. Oyun sesi kapalıyken de konuşma duyulur, biri konuşurken oyun sesi kendiliğinden yarıya iner.

## Klavye ve fare

Bilgisayarda her şey klavyeden yapılır, fare yalnız kamerayı döndürür (tekerlek yaklaştırır). Kamera bıraktığın açıda kalır, kendiliğinden geri dönmez; her kamera kendi açısını hatırlar. U ya da farenin orta tuşu kamerayı aracın arkasına alır. Tuşların hepsi Ayarlar > Tuşlar bölümünden değişir; oyundaki yazılar ve öğretici seçtiğin tuşu gösterir.

| Tuş | İş |
| --- | --- |
| W A S D / oklar | Yürü, sür. S önce frendir, durunca geri vitese geçer |
| E / Enter | Bin, al, kullan / araçtan in |
| I, Boşluk | Kontak, el freni |
| 1 2 3 | D, N, R vites |
| L K H | Far, dörtlü, korna |
| X / Z / 4 | Diferansiyel kilidi / 4x4 / düşük vites |
| R F, T G | Çatal, damper ve ekskavatör kolları |
| A D, W S, R F, ↑ ↓ | Vinçte: döndür, bomu uzat, bomu kaldır, kanca |
| Y | Ekskavatör: kol ile sürüş arasında geç |
| V / B / N | Vinç: çek / sal / halatı topla |
| M, J | Harita, en yakın servise yol tarifi |
| Page Up, Page Down | Mini haritayı yakınlaştır, uzaklaştır |
| O | Arkadaşlarla konuş (basılı tut) |
| Tab, Q, P | Siparişler, çanta (yaya), ekip |
| C, Shift, F1 | Kamera, koş, tuş listesi |
| Esc | Ana menü / geri |

## Yakıt

Haritada pompa simgesi olan on bir istasyondan birine yanaş, motoru kapatıp in. Adaya yürü, pompayı eline al, deponun ağzına tak: litre ve tutar akarken istediğin yerde durdur, sonra pompayı yerine as. Hortum 5,6 metre uzar. Yolda kalırsan ana menüdeki Tır Servisi bidonla 60 litreye kadar getirir, daha pahalıdır.

## Kamyon galerisi

Tır galerisinin yanındaki sekmede altı damperli kamyon durur: Emektar Damper, Karaca 6x4, Boz Ayı Damper, Sarp 8x4, Yol Kralı Damper ve Kara Elmas V8. Her birinin kasa hacmi, tonajı, gücü ve kabini farklıdır; büyük kasalı kamyon daha çok kazandıran dökme işleri açar. Kamyon ayrı satın alınır, tırın yerini almaz.

## Tır galerisi

Ana menüden, siparişlerden ya da depodan açılır. Tırlar garaj salonunda 3D durur: A / D ya da oklarla gez, sürükleyerek döndür, C ile kabine bin, Enter ile satın al, Esc ile çık. Telefonda aynı işler ekrandaki düğmelerle yapılır.

## Hasar, bakım ve tamir atölyesi

Tır kullandıkça motor yağı, radyatör suyu, fren balatası ve lastikler eskir; çarpınca tamir yüzdesi hemen artar. Bakımsız tır güç kaybeder, hararet yapar, geç durur. 

Çarpınca araç, çarpmanın hızına ve yönüne göre ezilir: hafif dokunuşta çizik, 35 km/s'te göçük, 50 km/s'ten sonra ön düzen dağılır, cam çatlar, far söner, radyatörden buhar çıkar. Bu bütün araçlarda geçerlidir ve ezikler kayda yazılır.

- %50: ekranda arada bir "Lütfen en yakın tamir istasyonuna uğrayın" yazar. %60'ta sıklaşır, %70'ten sonra hiç kapanmaz.
- %50'den sonra motor arada bir kendiliğinden stop eder, hasar arttıkça sıklaşır (20 dakikada %60'ta yaklaşık 8, %90'da yaklaşık 25 kez). Kontağı yeniden çevir; bazen iki üç denemede çalışır. Her seferinde ekranda acil servise gitmen gerektiği yazar.
- %60-70 arasında araç yavaşlar, %80-90'da neredeyse sürünür.
- Tamir menüden yapılmaz. Haritada anahtar simgesi olan 15 atölyeden birine git, burnu önde içeri gir, sarı çizgilerin arasında dur, E'ye bas ve yapılacak işi seç. Ustalar aracı liftle kaldırır, kaynak yapar, tekeri söker, çekiçle kaportayı düzeltir. "Geç" ya da Esc sahneyi atlar.
- İş bitince E ile usta aracı kapının önüne çıkarır.
- %70'in üstünde ana menüdeki servisten çekici çağırabilirsin (900 ₺): aracı en yakın atölyenin kapısına bırakır.

## Hız ve tonaj

Boş tır hızlıdır, yük bindikçe azami hız ve kalkış düşer. Her tırın bir üst sınırı vardır: Emektar 12, Bozkır 16, Zilar 131 18, Boz Ayı 6x6 20, DAFAR 480 23, Tatrak 815 24, Kuzey V8 25, Kara Kurt 6x6 26, Volgrad RTX 26, Riverland T900 27, Yol Kralı 28, Maner TGS 30 ton. Tablette yükün yanında bu tırla düz yolda ne kadar gideceğin yazar. Sınırı aşan yük kilitli değildir: kart hangi tırın daha uygun olduğunu yazar, siparişi alırken onay sorulur. Üstteki süzgeçler: Hepsi, Yakın, Uzun yol, Ağır yük. Uzun yol seferleri 4,6 km'den uzundur, fazla öder.

## Ağır yük ve vinç

On iki sahada 40 tonluk mobil vinç durur. Ağır yük işinde:

1. Tırı vincin yanındaki çizgili şeride çek, in, vince bin.
2. "Dorseye yükle" düğmesi (E) işi baştan sona kendi yapar: kancayı takar, yükü kaldırır, döndürür, dorseye oturtur. Elle de kullanılır: A D döndürür, W S bomu uzatıp kısaltır, R F bomu kaldırıp indirir, ↑ ↓ kancayı oynatır. Yük halatta sallanır, bir yere çarparsa hasar alır.
3. İn, yükü zincirle bağla, yola çık. Varınca aynı sırayla zinciri çöz, vinçle işaretli alana indir.

Yükler 5,8 ile 26 ton arasındadır. Emektar'ın sınırı 12 tondur: 18 tonla dik ya da çamurlu rampada 4-14 km/s'e, 24 tonla 3-6 km/s'e düşer, 26 tonla çoğu yerde yürüyemez. Yol Kralı 26 tonla aynı rampaları 15 km/s ile çıkar. Yük ne kadar ağırsa düşük vites, 4x4 ve diferansiyel kilidi o kadar gerekir.

## Tırını geliştirme

Tamircide ya da galeride her tır ve kamyon ayrı ayrı geliştirilir; takılan parça aracın üstünde görünür: çamur lastiği (2 kademe), güçlü motor ve dik egzoz (3), makas ve şasi takviyesi (2, daha çok yük taşır), yedek yakıt deposu (2), şnorkel (derin suda motor stop etmez), güçlü vinç (2, uzun halat) ve tepe lambası. Emektar'ı bırakmadan ağır yüke sokabilirsin.

## Boya

Boya yalnız tamircide, aracın atölyenin içindeyken yapılır. Panelde renge dokununca araç o boyayla görünür; beğenirsen ustalar astar atıp boyar. Düz renkler 4.000-8.000 ₺, geçişli ve desenli on boya (gün batımı, alev, kamuflaj, eski usul şerit, altın işleme ve başkaları) 20.000-50.000 ₺'dir. Desen tırın dorsesine, kamyonun damperine de geçer. Yıkama yalnız yıkama istasyonunda olur.

## Cep telefonu ve kurtarma

Telefonun çalar: yolda kalan sürücüler, şoförlerin, müşterilerin arar. 6 ya da "Cevapla" ile açarsın. Yardıma gitmeyi kabul edersen yeri haritada çıkar. Depodaki yol yardım aracının dolaplarında akü takviyesi, bidon, yedek teker, halat gibi malzemeler vardır: arızaya uygun olanı alıp aracı çalıştır, batmış ya da devrilmiş olanı vinçle çıkar. Ücreti arayan baştan söyler, iş zorlaştıkça ve yol uzadıkça artar. Tır, kamyon ya da yol yardım aracı uzaktaysa Siparişler ekranından ücretle yanına çağırırsın.

## Şirket: şoförler ve müşteriler

Şirket ekranından boştaki tırına şoför tutarsın, sen sürerken o da iş yapar. Bazen batar ve arar; gidip çıkarırsın. Her sahanın müşterisi seni tanır: sağlam ve zamanında teslim güveni artırır, iyi müşteri daha çok öder; hasarlı mal götürürsen küser.

## Kantar ve dağ yolları

Yol üstündeki kantarda dur, memur evraklarına baksın; uygunsa bariyer açılır. Fazla yük, bağlanmamış ya da sızdıran yük ceza yer. Kantardan önceki tabela dağ yolunu gösterir: kantar yoktur ama yüksek rampaları vardır.

## Dinlenme tesisleri, açlık ve uyku

Ekranın altındaki Yemek, Uyku ve Tuvalet çubukları ihtiyaçlarındır. Tesislerin içine girilir: marketten yiyecek al (çantandan yersin), lokantada masaya otur ve garsona söyle, tuvaleti kullan, elini yıka, şoför odasında uyu. Uykusuz sürersen gözlerin kapanır ve tır kayar. Yolda ağaç dibi ve kabinde kestirmek de olur.

## Özel yükler ve hikâye görevleri

İki işten sonra özel yükler çıkar: soğuk zincir (motor kapalıyken ısınır), canlı kuzu (sarsıntı ve sert fren huzurunu kaçırır), tehlikeli sıvı (sert sürüşte sızar, kantarda sıkı denetlenir). Hikâye görevleri teslim sayın arttıkça telefonla gelir: selde kalan köye ilaç, yıkılan köprüye malzeme, karda kalan yayla ve dört görev daha. Listesi Şirket ekranındadır.

## Lastik patlaması

İlk işten sonra yolda ara sıra bir lastik patlar. Yavaşla, düz yerde dur, el frenini çek ve in. Sönük tekerin yanında E'yi (telefonda düğmeyi) basılı tutarak sırayla ilerle: krikoyu kur, bijonları gevşet, tırı kaldır, bijonları sök, tekeri çek. Sonra dorsenin sağ altındaki yedeği indir, yuvarla, tak, bijonları tak, krikoyu indir, sık. Patlak tekeri dorsenin altına as. Merkezlerdeki yirmi lastikçiden birine götür: usta tamir eder (350 ₺), parlayan tekeri alıp yerine asarsın. Yedeğin yoksa yeni lastik 1.500 ₺, ana menüdeki Servis'ten gezici lastikçi 2.500 ₺.

## Yol hayatı

Yolda karşından ve arkandan tırlar gelir. Modelleri, renkleri ve yükleri (konteyner, tenteli kasa, boru, tomruk, saman ve başkaları) her seferinde değişir. Şeridinde gider, dönemeçte ve yokuşta yavaşlar, dar yerde sırasını bekler, arkasında kalırsan sağa çekilir, yolu kapatırsan korna çalıp geri çıkar. Çamura saplanırsan önünde durur: ön halatını onun tırına bağla, seni çekip çıkarsın. Yolda ayrıca yol çalışması (yol yarıya iner, levhalı görevli sırayı gösterir), iple araba çeken adamlar (yanlarına gidip E'yi basılı tut, yardım et), yola dökülen variller (kenara yuvarla), lastiği patlayan arabalar (yardım et) ve el arabalı köylüler vardır. Yardım ettiğin herkes ücretini öder. Daralan yerden bir şey devirmeden geçersen para kazanırsın. Seferde önüne yeni ağaçlar devrilir, uzun süre batmadan gidersen ileride yeni bir batak açılır. Devrik ağacı yoldan kaldırana 450 ₺ ödenir.

Yol tıkanınca kimse durup beklemez. Şoförler engelin yanından omuza çıkıp dolaşır, burun buruna gelen iki tırdan biri geri çıkıp yer açar, şoför inip yola devrilmiş ağacı keser ve parçalarını kenara taşır. Geçit hiç yoksa (yıkık köprü gibi) geri dönüp başka yola gider.

**Yola çek:** Aracın devrilir, saplanır ya da yoldan çıkarsa ekranda "Tırı yola çek · 300 ₺" düğmesi çıkar (klavyede `5`). Çekici aracı en yakın boş yol yerine düz koyar, dorseden düşen yükü geri yükler. Tır, kamyon, forklift ve ekskavatörde çalışır. Paran 300 ₺'den azsa kalanını alır.

## Harita ve navigasyon

Sol alttaki yuvarlak harita araçla döner: kabartmalı arazi, orman, nehir ve yollar oyunun gerçek arazisinden bir kez hazırlanıp saklanır. Mavi çizgi yolun, kırmızı parçalar bilinen tehlikelerdir. Yoldan çıkınca rota yeniden hesaplanır. Yerdeki yarı saydam oklar büyük haritadaki "Yolda yön okları" kutusundan kapanır.

M büyük haritayı açar: tekerlek yakınlaştırır, fare sürükler. Bir yere tıklayıp yol tarifi al ya da ara nokta koy (sağ tık doğrudan koyar). İki yol varsa "Güvenli yol" ve "Kısa yol" arasından seçersin. Haritanın tamamı baştan açıktır; derin çamur, su geçidi, dik yokuş, bozuk köprü ve devrilmiş ağaç sen görünce işaretlenir, köprü onarılınca ya da ağaç kalkınca silinir. Gezdiğin yerler kayda yazılır.

## Bölgeler

Dünya 12,3 × 12,3 km'dir. Eski harita ortada olduğu gibi durur, çevresini on yeni bölge sarar:

| Bölge | Ne var |
| --- | --- |
| Karagöl Sazlığı | Su basmış yol, derin balçık, kazık üstünde evler, iskeleler, balık yükü |
| Karlı Geçit | Kar ve buz, kar kazıkları, donmuş dönemeçler; zincir takmak gerekir |
| Taşlı Kanyon | Uçurum kenarı, kaya basamakları, taş ocağı |
| Kuzgun Dağı | İki karanlık maden tüneli, kuyu, kömür ve cevher |
| Karasu Barajı | Üstünden geçilen baraj, göl, dolu savak, santral |
| Kızılkum | Tekerin gömüldüğü kum yolu, kum ocağı |
| Eski Gar | Ray geçitleri, lokomotif, vagonlar, ray yükü |
| Kuzgun Ormanı | Kereste kampı, sık orman |
| Mor Yayla | Çiçekli açık arazi, yayla evleri, arı kovanları |
| Eskiköy | Terk edilmiş yıkık köy, şelale, çökmüş asfalt |

Her yol türü ayrı sürülür: kuru asfalt en iyi tutar, sonra taş, kum, kar ve buz gelir. Kum tekeri yavaşlatır, kaya sarsar, buz fren mesafesini uzatır, derenin akıntısı aracı yana iter. Kar zinciri çantadan bir kez alınır (450 ₺); karda ve buzda tutunmayı artırır, kuru yolda yavaşlatır. Tünelde farlarını yak, kamera duvardan geçmez, motor sesi yankılanır.

Haritada 57 köprü vardır. Dokuz yerde heyelan yolun yarısını kapatır: kenardan geç ya da inip taşları yuvarla (hepsi temizlenince 180 ₺). On gözetleme kulesine çıkınca çevredeki tehlikeler haritana işlenir. Sekiz kampta dinlenip kaydeder, bulduğun kamplar arasında aracınla geçiş yaparsın. On keşif noktası para ve deneyim verir.

Beş radyo ve görev merkezi vardır (haritada anten simgesi). İçeri girince üç şey yaparsın: sıradaki havayı öğrenirsin, 5 km çevredeki tehlikeleri haritana işletirsin ve ücreti %40 yüksek, süresi kısa bir acil sefer alabilirsin. Yeni acil sefer her teslimattan sonra gelir.

Tünellerin tavanından su damlar, duvarlardan sızar ve yerde birikir. Damla sesi tünelde yankılanır.

Kod: `js/bolge.js` (bölgeler, yollar, baraj ve şelale arazisi), `js/dis.js` (sahalar, işler, tüneller, raylar), `js/yerler.js` (kule, kamp, keşif, heyelan, zincir). `js/tunelsu.js` (tünel suyu ve çeşme). Modeller: `tools/koy_bolge.py` (`assets/bolge.js`), saha ve şehir yapıları `tools/koy_sanayi.py` ile `tools/koy_sehir.py` (`assets/sanayi.js`). Paketleme: `BOLGE=1` ya da `BOLGE=2` ile `python tools/koy_paket.py assets`.

### Tabelalar ve sokak lambaları

Yol kenarında hız sınırı, viraj, kasis, geyik, kaygan yol, dar köprü, su baskını gibi küçük levhalar vardır. Köylerde ve sahalarda yer adı tabelaları, kavşaklarda uzaklık yazan yön tabelaları, köy girişlerinde elle yazılmış tahta levhalar durur. Hepsi paslı, çamurlu ve hafif eğridir; gece farla parlar. Tırla çarpınca devrilir.

Köylerde, kavşaklarda ve sahalarda az sayıda sokak lambası vardır. Işıkları bilerek loştur ve yalnız altlarını aydınlatır. Kimi cızırdayıp göz kırpar, kimi sönmek üzeredir, kimi hiç yanmaz. Hava kararınca, bir de şiddetli yağmurda yanarlar.

Kod: `js/levha.js` (`Levha`: levha resimleri, yerleşim, devrilme; `Lamba`: direkler, ışık, arıza). Resimler ve sesler kodla üretilir, dış dosya yoktur.

## Yaşayan dünya

Yol boyunca 36 dağ mahallesi var; ilki ve en kalabalığı Sisliyayla. Haritada yakınlaşınca evleri ve adları görünür. Evlerin bacası rüzgârla savrulan dumanla tüter, pencereleri akşam yanar, gece yarısına doğru söner; bazı evler terk edilmiştir. Bahçelerde çamaşır, bayrak, odunluk, kümes, kuyu, bostan ve eski traktör bulunur. Evler, çitler ve eşyalar katıdır, tır içinden geçmez.

Hayvanlar kendi yerinde yaşar: inek ve koyun merada otlar, tavuk kümesin çevresinde eşelenir, köpek yaklaşan araca havlar, geyik ve tavşan ormanda gezer, kelebek gündüz ve yağmursuz havada çiçeklerde uçar, kurbağa su kenarında ve yağmurdan sonra çoğalır, kuşlar çite ve çatıya tüner. Kurt sürüsü gece ve karda, tilki çayırda, ayı derin ormanda ara sıra görünür. Yaya yaklaşırsan ayı önce homurdanır, sonra üstüne yürür ama zarar vermez; korna uzaklaştırır. Motor ve korna hayvanları ürkütür. Motoru kapatıp beklersen geri gelirler.

Sis katmanlıdır: sabah vadide ve derede toplanır, öğlene doğru açılır, rüzgârla kayar. Sesler dünyadaki yerinden gelir (kulaklıkla en iyisi): gündüz kuşlar, sabah horoz, gece cırcır böceği, baykuş ve kurbağa, uzaktan köpek ve çan, evin yanındaysan çatıya vuran yağmur.

Kod: `js/koy.js` (köyler), `js/hayvan.js` (hayvanlar), `js/doga.js` (sesler), `js/hava.js` ve `js/post.js` (sis).

## Çamur, hava ve köprüler

Yollar aynı genişlikte değildir: ana toprak yollar 5-6 m, orman yolları 3,5-4,5 m olur. Orman yolunda iki derin tekerlek kanalı, yüksek bir orta sırt, kabarık kenarlar ve hendek vardır; hafif, orta ve ağır çamur birbirini izler. İki tır omuzlara çıkarak zor geçer, her 130-160 metrede bir geniş karşılaşma cebi bulunur: karşıdan gelen tır orada durup seni bekler.

Yağmur başlayınca yol ıslanıp parlar, çukurlardaki su yükselir; dinince yavaş yavaş kurur. Tekerler suda dalga ve iz bırakır, boşa dönen teker çamurlu suyu arkaya savurur. Çamurda giderken tekerler arkaya ve iki yana çamur saçar; hızlandıkça ya da patinaj yaptıkça artar. Çamurda sürdükçe tekerler, çamurluklar ve kasanın altı kirlenir; yıkama istasyonunda temizlenir.

Tekerlek izleri çamuru gerçekten kazar ve kalıcıdır; aynı izden geçtikçe derinleşir. Her teker ayrı batar, boşa döndükçe altını oyar. Su kanalların dibinde toplanır. Ağır yerde yüklü kamyon kilitsiz kalabilir: önce 4x4 ve kilit, sonra düşük vites, olmazsa vinç. Yumuşak zeminde yük arttıkça tekerler batar, 4x4 ve diferansiyel kilidi fark eder, düşük vites (en çok 16 km/s) çekişi artırır. Sağ alttaki şema hangi dingilin çektiğini gösterir. Hava açık, kapalı, çiseleyen, yağmurlu, sisli ya da karlı olabilir.

Köprüler ahşap, kütük, demir ya da betondur ve sağlam, hasarlı ya da yıkıktır. Her köprünün taşıma sınırı vardır: hafif işlerde bazıları 12 tona kadar iner, yükün ağırlaştıkça sınırlar da yükselir. Sınırı aşarsan köprü çatırdar, sonra çöker; navigasyon ağır yükte böyle köprüden kaçınır. Yıkık köprüde onarım işini al, malzemeleri getir, tomrukları tırın vinciyle çek, tahtaları döşe: yol herkese açılır ve kayda geçer.

## Grafik

Düşük, Orta, Yüksek ve Ultra. Ultra güçlü ekran kartı içindir: 4096 gölge, daha uzak ve sık orman, sık ot, tam çözünürlük ortam gölgesi. Oyun yavaşlarsa çözünürlük kendiliğinden düşer.

## Geliştirme

- `js/`: oyun kodu, düz script. `lib/`: three.js r170. `assets/`: modeller, dokular ve sesler (base64).
- `assets/tir/`: satın alınabilir 12 tır. Her tırın dosyası yalnız kullanılınca iner; tanımları `js/tirlar.js`, 3D galeri `js/galeri.js` içindedir.
- `assets/kamyon/`: damperli kamyonların şasi, damper ve kapak modelleri; kabinleri `assets/tir/` içindedir. `tools/kamyon.py` ikisini de modeller ve pişirir, `tools/paket.py` paketler, `tools/parca.py` ortak parçalardır. `js/kamyonlar.js`: kamyon tanımları, damper, kasadaki yük ve satın alma.
- `tools/ekskavator.py` ekskavatörü modeller (`assets/ekskavator.js`). `js/ekskavator.js`: paletler, silindirler, malzemeler, kazma, tek düğmeyle kova (`Kazi`) ve yükleme yerleri (`KAZI`).
- `tools/foto/`: tırları fotoğraftan modelleme. `kamera.py` fotoğrafın kamerasını çözer, `tirlar.py` ölçülen kesitlerden gövdeyi kurar, `foto.py` fotoğrafı kaplama olarak giydirir. `onar.py` fotoğraftaki aynanın arkasında kalan bozuk yerleri temizler, gerçek ön ve kapı camını, lastik fitilleri ve silecekleri kurar (`python onar.py <paket klasörü> <çıktı klasörü>`). Yeniden üretmek için: `bash tools/foto/yap.sh tools/foto/kaynak <geçici klasör> <python>`.
- `js/catal.js`: forklift yardımı (hizalama, otomatik alma/bırakma). `js/yolda.js`: saplanma, kazık, halat ve kumanda. `js/yika.js`: yıkama. `js/saha.js`: yeni sahaların binaları. `js/kabin.js`: tır kabini ve direksiyonu tutan eller.
- `tools/kabin.py` kabini kurar ve ışığını pişirir, `kabin_paket.py` paketler. Her tırın kendi kabini vardır; malzeme ve donanım farkları `tools/kabin_stil.py` içindedir. Hepsini üretmek için: `bash tools/kabin_tum.sh <çıktı> <bpy'li python> <gltf-transform klasörü> [stil…]`. Oyun `assets/kabin/<ad>.js` dosyasını yalnız o tır kullanılınca indirir.
- Web sayfası: `python tools/sayfa.py <boş klasör>` sayfaya konacak klasörü hazırlar. Sonradan inen tır, kamyon, kabin ve işçi dosyaları kayıpsız sıkıştırılır (`js/core.js` içindeki `icerik` açar); masaüstü sürümü dosyaları sıkıştırmadan kullanır.
- Yedi yeni tırın gövdesi `tools/hyper` ile işlenir. `teker_sec` eski tekeri çamurluğa dokunmadan ayırır, `yuva` ön tekerin iç davlumbazını ölçüp kapatır, `gorunur` yalnız gerçekten görünmeyen yüzleri atar. Eski tırların kabin altındaki motor tüneli `kapi.js` içindeki `tun` değerinden kurulur.
- Su birikintilerinin seviyesi `suL` işlevindedir (`world.js` ile `gfx.js` içinde aynı formül). Yağmur olmadan da teker izlerinde ve çukurlarda su durur, yağmurla artar.
- Yedi yeni tırın kabini ayrı parçalardan kurulur: kabuk `tools/kabin2.py` (`kabin_stil2.py`, `kabin2_ek.py`), torpido, direksiyon ve vites kolu Hyper3D modelidir. `tools/hyper/torpido_ref.py` torpidonun referans resmini çizer, `kabin_parca.py` parçaları sadeleştirip tek kaplamaya toplar, `kabin_yer.py` göstergeleri ve düğmeleri `tools/hyper/yer/<tır>.json` dosyasındaki yerlere, yüzeye oturtur. Hepsi: `bash tools/kabin2_tum.sh <geçici klasör> <bpy'li python> <gltf-transform klasörü> <parça kökü> 2048 170 <tır>…`. Ortak küçük parçalar `assets/kabin/parca.js` içindedir; ibreleri, şalterleri, vites kolunun esnemesini ve ekranları `js/kabin.js` oynatır.
- `tools/cekici.py` Emektar'ı (başlangıç tırı) baştan modeller ve dokularını pişirir, `cekici_paket.py` `assets/tir/emektar.js` dosyasını yazar. Diğer dört tır fotoğraf kaplamalıdır.
- `js/kapi.js`: açılan kapılar ve binme/inme. Emektar'ın kapısı ayrı parçadır; fotoğraf kaplamalı tırlarda kapı `KAPI[k].P` sınırından gövdeden kesilir, eksik depo üstleri burada gerçek depoyla değiştirilir. Adam kapıyı açar, basamağı çıkar, oturur, kapı kapanır; eylem tuşuna yeniden basmak hızlandırır. `enterV`/`exitV` anında bindirip indirir, oyuncu yolu `Kapi.bin`/`Kapi.in` üzerindendir. Çok oyunculuda kapı ve tırmanış karşı tarafta da görünür (`kp` alanı).
- `tools/dorse.py` dorseyi modeller ve dokularını pişirir, `dorse_paket.py` `assets/dorse.js` dosyasını yazar. `pisir.py` ortak modelleme ve pişirme parçalarıdır. Dorse çekicinin boyasını alır.
- `tools/lastik.py` dişleri gerçek geometri olan lastikleri üretir (`assets/lastik.js`, `js/lastik.js`). `tools/istasyon.py` akaryakıt istasyonunu modeller ve ışığını pişirir, `istasyon_paket.py` paketler (`assets/istasyon.js`); elle yakıt doldurma `js/pompa.js` içindedir. `tools/malz.py` pişirilen işlerin ortak malzemeleridir.
- `tools/jant.py` beş tırın jantlarını modeller: delikler, bijonlar ve göbekler gerçek geometri (`assets/jant.js`).
- `tools/props2.py` yeni sahaların binalarını, yıkama köprüsünü ve kurtarma takımını üretir (`assets/ek.js`).
- `tools/`: içerik üretimi. `vehicles.py` ve `props.py` Blender (`bpy`) ile araç ve binaları, `insan.py`, `agac.py`, `ot.py`, `tarama.py`, `doku.py`, `ses.py` hazır içerikleri oyun biçimine çevirir; `pack.sh` hepsini paketler. `simtest.js` fizik testidir.
- `js/trafik.js`: yoldaki tırların yapay zekâsı ve yol sahneleri; odada tırları kurucu hesaplar, sahnelerin yeri saatten gelir. `tools/yol_esya.py` el arabası, bariyer, koni, levha ve küreği modeller, `yol_paket.py` paketler (`assets/yol.js`).
- `js/teker.js`: lastik patlaması, kriko ve bijon aşamaları, yedek teker, lastikçiler. `tools/lastikci.py` dükkânı ve takımları (`assets/lastikci.js`), `tools/tir_yuk.py` yoldaki tırların yüklerini (`assets/yuk.js`) modeller; `pisir_son.py` ışığı pişirir, `pisir_paket.py` paketler.
- `tools/forklift.py` forklifti modeller ve pişirir (`assets/forklift.js`, `js/forklift.js`). `tools/bitki.py` yol kenarı bitkilerini kart dokusuna çevirir (`assets/bitki.js`); dizilişi ve araç altında ezilmesi `js/gfx.js` içindedir.
- `js/menu.js`: ana menü, kayıt yuvaları, şirket kurma ve profil. `js/galeri.js`: tır galerisi. `js/sahne.js`: ikisinin arka planı; gerçek 3D tır, perspektifi eşlenmiş fotoğraf plakasının önünde durur, ıslak zeminde yansır, ateş ve fener canlı yanar. `js/sirket.js`: seviye, tonaj, kazanç ve sipariş üretimi. `js/devrik.js`: yola devrilen ağaçlar, testere, taşıma. `js/saha2.js`: dokuz yeni yer.
- `tools/sahne_paket.py` plakaları ve menü kartlarını paketler (`assets/sahne.js`). `tools/firca.py` fırça darbelerini ve logoyu çizer (`assets/arayuz.css`). `tools/devrik.py` devrik ağacı, `tools/props3.py` yeni yerlerin yapılarını ve testereyi üretir.
- `js/tus.js`: tuş atamaları ve fare. `js/nav.js`: mini harita, büyük harita, keşif (`Kesif`), tehlikeler (`Teh`), yol okları (`Oklar`), rota ve ara noktalar. `js/ogret.js`: ilk işin öğreticisi. `js/bakim.js`: servis noktaları, aşınma ve tamirciler.
- Harita: uzakta `assets/uydu.js` (oyunun kendi dünyasından çekilmiş uydu görüntüsü), yakında oyun dünyasının kendisi çizilir. Arazi, yol ya da saha değişirse yeniden üret: `node tools/uydu.js <klasör> 0 16`, sonra `python tools/uydu_paket.py <klasör> assets/uydu.js`.
- Kalite: `js/main.js` içindeki `KAD` her kalitenin çözünürlük kademeleridir; oyun 60 kareyi tutturacak kademeyi kendisi seçer. Ölçek inmek hız kazandırmıyorsa (sorun ekran kartında değilse) netliğe geri döner. Düşük ölçekte çizilen kare `js/post.js` içindeki EASU geçişiyle keskin büyütülür. Kare biriktirme (TAA) bilerek kullanılmaz: çimen ve çakıl ayrıntısını siliyordu.
- Elle ölçek seçilince (%100, %75, %50) çözünürlüğe dokunulmaz; orta kalitede yalnız yan etkiler `ELLE` kademeleriyle kısılır. Orta ve düşükte arazi gölgelendirmesi ucuz yolu kullanır (`js/gfx.js`: `OKU`/`sev`, az katkılı katmanlar okunmaz). FPS göstergesi ekran kartının adını, kart ve işlemci süresini ayrı yazar.
- Su ve ıslaklık: `js/dalga.js` tekerlerin ve ayakların etrafında 25,6 m'lik alanda gerçek dalga denklemini ekran kartında çözer (orta 192, yüksek 384, ultra 512 göz; düşükte kapalı). `SUG` içindeki `suEg` su yüzeyinin eğimidir; arazi, nehir ve yansıma aynı işlevi kullanır, biri değişirse hepsi değişir. Yansıma `js/post.js` içindedir: ekranda görünen önce ekran uzayından alınır, görünmeyen yerde gök ve ağaç sırası (`cev`) tamamlar.
- `sacilim` (`js/vehicles.js`) tekerin savurduğu çamuru üretir: topak (tür 1), sulu damla (2) ve saçaklı çamur perdesi (3, gölgelendiricisi `Particles` içinde). Bakış açısı `Kam.bk` içinde kamera türüne göre tutulur.
- `GU.uIsl` yüzeyin ıslaklığıdır (yağmurda ~40 saniyede ıslanır, dakikalarca kurur), `W.wet` çukurlardaki su seviyesidir ve daha yavaş değişir. Araç kiri `uberMat` içinde bölgelidir: teker, çamurluk, etek ve kasa altı (`kirli` dingil yerlerini verir).
- `tools/gok.py` gökyüzü panoramalarını paketler (`assets/gok.js`).
- `tools/muzik.py` ana menü müziğini notalardan çalar (`assets/muzik.js`), `tools/props4.py` tamirci tabelasını ve eski binayı üretir (`assets/tamirci.js`).
- `js/hasar.js`: çarpma ezikleri, saçılan parçalar, çatlak cam, far. `js/tamir.js`: atölyeye park, liftler, ustalar, tamir kamerası, çekici. `tools/koy_tamir.py` atölyeyi ve takımları modeller (`BOLGE=3 python koy_paket.py assets`, çıktı `assets/tamir.js`).
- `js/ariza.js`: hasarlı aracın stop etmesi ve zor çalışması. `js/agiryuk.js`: ağır yükler, rampa hesabı, onay penceresi. `js/vinc.js`: mobil vinç, sahaları, halat ve sarkaç fiziği, tek düğmeyle yükleme. Modeller: `tools/vinc.py` (`assets/vinc.js`), `tools/agir_yuk.py` (`assets/agir.js`).
- `js/gelis.js`: araç geliştirme (`tools/gelis_parca.py`, `assets/gelis.js`). `js/telefon.js`: telefon (`tools/telefon.py`, `assets/telefon.js`: Blender'la çizilen çerçeve ve kişi resimleri). `js/boya.js`: boya atölyesi ve desenler (`tools/desen.py`, `assets/desen.js`). `js/kurtar.js`: yol yardım aracı ve kurtarma (`tools/yardim.py`, `assets/yardim.js`). `js/sofor.js`: şoförler ve müşteri güveni.
- `js/kantar.js`: kantar, memur, bariyer. `js/tesis.js`: tesis içi, ihtiyaçlar (`Ihtiyac`). `js/ozel.js`: özel yükler. `js/hikaye.js`: hikâye görevleri. Kantar, tesis ve özel yük modelleri: `tools/koy_tesis.py` (`BOLGE=4 python koy_paket.py <klasör>`, çıktı `assets/tesis.js`).
- Hazır içeriklerin kaynakları ve lisansları: [LISANS.md](LISANS.md).
- `js/kum.js`: taneli dökme malzeme ve kovadaki yük. `js/agir.js`: ağırlık merkezi, düşük vites, kabin yaylanması. `js/kopru.js`: parçalı köprüler, tonaj, çökme ve onarım. `js/hava.js`: hava durumu, sis, rüzgâr, kar. `js/kamera.js`: ağırlık hissi veren kamera ve süspansiyon, kabin, çevre sesleri. `js/sasi.js`: araçların eksik şasi parçaları.
