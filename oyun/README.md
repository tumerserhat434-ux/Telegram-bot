# Çamur Yolu

Çamurlu dağ yollarında tır ve kamyonla yük taşıma simülasyonu. Tarayıcıda çalışır, kurulum istemez: `index.html` dosyasını açman yeterli. Telefonda dik tutsan da oyun yatay görünür.

## Nasıl oynanır

Oyun garajda, ana menüde açılır. İlk girişte nakliye şirketini kurarsın (ad, renk, logo); sonra "Sür" ile yola çıkarsın. Oyundayken Esc ya da sağ üstteki menü düğmesi garaja döndürür.

1. Menüdeki İşler'den ya da sağ üstteki tabletten sipariş al. Kartta tonaj ve tırının o yükle rampada ne kadar zorlanacağı yazar. Ağır yük çok kazandırır; daha ağır işler seviye atladıkça açılır, güçlü tır rampada zorlanmaz.
2. Paletli işlerde forklifte bin, paletleri dorseye yükle, inip kayışla bağla. Palete yaklaşınca yerde giriş yolu çıkar (yeşil = hizada); "Paleti al", "Dorseye yükle" ve "Paleti buraya indir" düğmeleri işi kendi yapar, elle de sürülebilir. Mıcır işlerinde kepçe veya ekskavatörle damperli kamyonu doldur.
3. Kontağı çevir, el frenini indir, D'ye al ve yola çık.
4. Çamurda diferansiyel kilidini ve 4x4'ü aç.
5. Yolda batağa saplanırsan (çoğu işte 1-2 kez, bazen hiç) in, ön tampondaki tamburdan halatı al, ağaca bağla ya da demir kazık çak, çantadan kumandayı alıp ÇEK'e basılı tut. Çıkınca halatı ve kazığı topla.
6. Yola ağaç devrilmişse (iş başına çoğunlukla iki kez) in, gövdeyi testereyle iki yerden kes, parçaları yol kenarına taşı. İstersen halatı ağacın tepesine bağlayıp kenara da çekebilirsin.
7. Tır kirlenince depo, kasaba, maden ya da gümrükteki yıkama istasyonuna gir. Temiz araçla teslim %5 fazla öder.
8. Varınca kayışları çöz, paletleri yeşil alana indir ya da damperi kaldır.

## Birlikte oynama

Ana menüdeki Ekip ya da haritanın yanındaki ekip düğmesi. Oda kur, arkadaşın açık odalardan katılsın (en çok 6 kişi). Herkesin tırı ve siparişi kendine; forkliftler, kepçe, ekskavatör ve damperli kamyon ortak. Arkadaşının yükünü taşıyana sipariş bitince pay gelir; halat arkadaşın tırına bağlanabilir, onun vincini de kumandayla sen çekebilirsin, tırına yolcu binilebilir.

Bağlantı claude.ai sayfasının `room` yeteneğiyle kurulur: yalnız sayfayı claude.ai hesabıyla açan davetliler birbirini görür. Dosyadan açınca oyun tek kişiliktir. Kod: `js/ag.js` (başındaki not kuralları anlatır); `tools/oda_taklit.js` bağlantıyı yerelde taklit eder.

## Klavye

| Tuş | İş |
| --- | --- |
| W A S D / oklar | Yürü, sür |
| Esc | Ana menü / geri |
| E | Bin, in, etkileşim; ağaç keserken basılı tut |
| I | Kontak |
| Boşluk | El freni |
| X / Z | Diferansiyel kilidi / 4x4 |
| V | Vinç |
| L / C | Far / kamera |
| M / B | Siparişler / ekip |
| N | Büyük harita |
| Q | Çanta (yaya) |
| R F, T G | Çatal, kepçe ve damper kolları |

## Geliştirme

- `js/`: oyun kodu, düz script. `lib/`: three.js r170. `assets/`: modeller, dokular ve sesler (base64).
- `assets/tir/`: satın alınabilir beş tır (Emektar, Bozkır, Boz Ayı 6x6, Kuzey V8, Yol Kralı). Her tırın dosyası yalnız kullanılınca iner; tanımları ve galeri `js/tirlar.js` içindedir.
- `tools/foto/`: tırları fotoğraftan modelleme. `kamera.py` fotoğrafın kamerasını çözer, `tirlar.py` ölçülen kesitlerden gövdeyi kurar, `foto.py` fotoğrafı kaplama olarak giydirir. Yeniden üretmek için: `bash tools/foto/yap.sh tools/foto/kaynak <geçici klasör> <python>`.
- `js/catal.js`: forklift yardımı (hizalama, otomatik alma/bırakma). `js/yolda.js`: saplanma, kazık, halat ve kumanda. `js/yika.js`: yıkama. `js/saha.js`: yeni sahaların binaları. `js/kabin.js`: tır kabini ve direksiyonu tutan eller.
- `tools/kabin.py` kabini kurar ve ışığını pişirir, `kabin_paket.py` paketler. Her tırın kendi kabini vardır; malzeme ve donanım farkları `tools/kabin_stil.py` içindedir. Hepsini üretmek için: `bash tools/kabin_tum.sh <çıktı> <bpy'li python> <gltf-transform klasörü> [stil…]`. Oyun `assets/kabin/<ad>.js` dosyasını yalnız o tır kullanılınca indirir.
- `tools/dorse.py` dorseyi modeller ve dokularını pişirir, `dorse_paket.py` `assets/dorse.js` dosyasını yazar. `pisir.py` ortak modelleme ve pişirme parçalarıdır. Dorse çekicinin boyasını alır.
- `tools/props2.py` yeni sahaların binalarını, yıkama köprüsünü ve kurtarma takımını üretir (`assets/ek.js`).
- `tools/`: içerik üretimi. `vehicles.py` ve `props.py` Blender (`bpy`) ile araç ve binaları, `insan.py`, `agac.py`, `ot.py`, `tarama.py`, `doku.py`, `ses.py` hazır içerikleri oyun biçimine çevirir; `pack.sh` hepsini paketler. `simtest.js` fizik testidir.
- `js/menu.js`: garaj salonu, ana menü, şirket kurma ve kariyer. `js/sirket.js`: seviye, tonaj, kazanç ve sipariş üretimi. `js/devrik.js`: yola devrilen ağaçlar, testere, taşıma. `js/saha2.js`: dokuz yeni yer.
- `tools/garaj.py` salonu kurup ışığını pişirir, `garaj_paket.py` paketler (`assets/garaj.js`). `tools/devrik.py` devrik ağacı, `tools/props3.py` yeni yerlerin yapılarını ve testereyi üretir.
- Hazır içeriklerin kaynakları ve lisansları: [LISANS.md](LISANS.md).
