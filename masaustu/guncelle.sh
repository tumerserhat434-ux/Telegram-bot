#!/bin/bash
# Kurulu Windows sürümü için küçük güncelleme dosyası üretir (assets değişmediyse yeter): bash guncelle.sh <boş çalışma klasörü> <çıktı.exe> <sürüm>
set -e
B=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1"; C=$(realpath "$1"); O=$(realpath -m "$2")
[ -z "$(ls -A "$C")" ] || { echo "çalışma klasörü boş olmalı"; exit 1; }
mkdir "$C/oyun"; cp -r "$B/../oyun/"{index.html,stil.css,js} "$C/oyun/"
sed -i 's#<link rel="stylesheet" href="https://fonts.googleapis.com[^>]*>#<link rel="stylesheet" href="yazi/yazi.css">#; /rel="preconnect"/d' "$C/oyun/index.html"
grep -q 'yazi/yazi.css' "$C/oyun/index.html"; ! grep -q 'googleapis' "$C/oyun/index.html"
makensis -V2 -DOYUN="$C/oyun" -DCIKTI="$O" -DIKON="$B/simge.ico" -DSURUM="$3" "$B/guncelle.nsi"
ls -la "$O"
