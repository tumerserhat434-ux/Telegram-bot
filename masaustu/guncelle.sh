#!/bin/bash
# Kurulu Windows sürümü için küçük güncelleme dosyası üretir (kod + istenen içerik dosyaları): bash guncelle.sh <boş çalışma klasörü> <çıktı.exe> <sürüm> [assets/x.js …]
set -e
B=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1"; C=$(realpath "$1"); O=$(realpath -m "$2")
[ -z "$(ls -A "$C")" ] || { echo "çalışma klasörü boş olmalı"; exit 1; }
mkdir "$C/oyun"; cp -r "$B/../oyun/"{index.html,stil.css,js} "$C/oyun/"
sed -i 's#<link rel="stylesheet" href="https://fonts.googleapis.com[^>]*>#<link rel="stylesheet" href="yazi/yazi.css">#; /rel="preconnect"/d' "$C/oyun/index.html"
grep -q 'yazi/yazi.css' "$C/oyun/index.html"; ! grep -q 'googleapis' "$C/oyun/index.html"
V=$3; shift 3; X=()
if [ $# -gt 0 ]; then
  for f in "$@"; do d=$(dirname "$f"); mkdir -p "$C/oyun/$d"; cp "$B/../oyun/$f" "$C/oyun/$f"; printf 'SetOutPath "$INSTDIR\\resources\\app\\oyun\\%s"\nFile "%s"\n' "${d//\//\\}" "$C/oyun/$f"; done > "$C/icerik.nsh"
  X=(-DICERIK="$C/icerik.nsh")
fi
makensis -V2 -DOYUN="$C/oyun" -DCIKTI="$O" -DIKON="$B/simge.ico" -DSURUM="$V" "${X[@]}" "$B/guncelle.nsi"
ls -la "$O"
