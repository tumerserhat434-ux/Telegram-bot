#!/bin/bash
# Windows kurulum dosyasını Linux'ta üretir. Gerekenler: nsis, node, npm paketi resedit (çalışma klasöründe), Electron win32-x64 zip'i.
# bash paketle.sh <electron-win32-x64.zip> <boş çalışma klasörü> <çıktı.exe>
set -e
B=$(cd "$(dirname "$0")" && pwd); Z=$(realpath "$1"); mkdir -p "$2"; C=$(realpath "$2"); O=$(realpath -m "$3")
[ -z "$(ls -A "$C")" ] || { echo "çalışma klasörü boş olmalı"; exit 1; }
U="$C/uyg"; mkdir "$U"; unzip -q "$Z" -x 'locales/*' 'resources/default_app.asar' -d "$U"; unzip -q "$Z" 'locales/tr.pak' 'locales/en-US.pak' -d "$U"
node "$B/exe.js" "$U/electron.exe" "$B/simge.ico" "$C/CamurYolu.exe"; mv -f "$C/CamurYolu.exe" "$U/CamurYolu.exe"; unlink "$U/electron.exe"
A="$U/resources/app"; mkdir -p "$A/oyun"; cp "$B/main.js" "$B/preload.js" "$B/package.json" "$A/"
cp -r "$B/../oyun/"{index.html,stil.css,LISANS.md,assets,js,lib} "$A/oyun/"; cp -r "$B/yazi" "$A/oyun/yazi"
# çevrimdışı yazı tipi
sed -i 's#<link rel="stylesheet" href="https://fonts.googleapis.com[^>]*>#<link rel="stylesheet" href="yazi/yazi.css">#; /rel="preconnect"/d' "$A/oyun/index.html"
grep -q 'yazi/yazi.css' "$A/oyun/index.html"; ! grep -q 'googleapis' "$A/oyun/index.html"
# kaldırıcının sileceği dosyalar: yalnız bizim kurduklarımız
(cd "$U"; find . -type f | sed 's#^\./##; s#/#\\#g; s#.*#  Delete "$INSTDIR\\&"#'; find . -mindepth 1 -depth -type d | sed 's#^\./##; s#/#\\#g; s#.*#  RMDir "$INSTDIR\\&"#') > "$C/liste.nsh"
makensis -V2 -DKAYNAK="$U" -DCIKTI="$O" -DIKON="$B/simge.ico" -DLISTE="$C/liste.nsh" -DSURUM="$(node -p "require('$B/package.json').version")" "$B/kur.nsi"
ls -la "$O"
