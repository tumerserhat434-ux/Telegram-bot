# Çamur Yolu

Çamurlu dağ yollarında tır ve kamyonla yük taşıma simülasyonu. Tarayıcıda çalışır, kurulum istemez: `index.html` dosyasını açman yeterli. Telefonda dik tutsan da oyun yatay görünür.

## Nasıl oynanır

1. Sağ üstteki tabletten sipariş al.
2. Paletli işlerde forklifte bin, paletleri dorseye yükle, inip kayışla bağla. Mıcır işlerinde kepçe veya ekskavatörle damperli kamyonu doldur.
3. Kontağı çevir, el frenini indir, D'ye al ve yola çık.
4. Çamurda diferansiyel kilidini ve 4x4'ü aç. Yine kalırsan vinci ağaca bağla ve çek.
5. Varınca kayışları çöz, paletleri yeşil alana indir ya da damperi kaldır.

## Klavye

| Tuş | İş |
| --- | --- |
| W A S D / oklar | Yürü, sür |
| E | Bin, in, etkileşim |
| I | Kontak |
| Boşluk | El freni |
| X / Z | Diferansiyel kilidi / 4x4 |
| V | Vinç |
| L / C | Far / kamera |
| R F, T G | Çatal, kepçe ve damper kolları |

## Geliştirme

- `js/`: oyun kodu, düz script. `lib/`: three.js r170. `assets/`: modeller, dokular ve sesler (base64).
- `assets/tir/`: satın alınabilir beş tır (Emektar, Bozkır, Boz Ayı 6x6, Kuzey V8, Yol Kralı). Her tırın dosyası yalnız kullanılınca iner; tanımları ve galeri `js/tirlar.js` içindedir.
- `tools/foto/`: tırları fotoğraftan modelleme. `kamera.py` fotoğrafın kamerasını çözer, `tirlar.py` ölçülen kesitlerden gövdeyi kurar, `foto.py` fotoğrafı kaplama olarak giydirir. Yeniden üretmek için: `bash tools/foto/yap.sh tools/foto/kaynak <geçici klasör> <python>`.
- `tools/`: içerik üretimi. `vehicles.py` ve `props.py` Blender (`bpy`) ile araç ve binaları, `insan.py`, `agac.py`, `ot.py`, `tarama.py`, `doku.py`, `ses.py` hazır içerikleri oyun biçimine çevirir; `pack.sh` hepsini paketler. `simtest.js` fizik testidir.
- Hazır içeriklerin kaynakları ve lisansları: [LISANS.md](LISANS.md).
