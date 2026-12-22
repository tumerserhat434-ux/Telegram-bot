#!/usr/bin/env bash
# 📱 Telefon modu (Android Studio emülatörü) için sunucuyu hazırlar:
# Android SDK, emülatör, Google Play'li Android 13 sistemi, adb, proxy köprüsü (gost), uiautomator2.
# KVM gerekir (/dev/kvm). Kullanım (repo klasöründe, root olarak):  bash deploy/setup_emulator.sh
# Bot normal modda çalışmaya devam eder; bu script sadece telefon modunu ekler.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a
cd "$(dirname "$0")/.."
REPO_DIR="$(pwd)"
[ "$(id -u)" -eq 0 ] || { echo "❌ root olarak çalıştır"; exit 1; }

SDK="${ANDROID_SDK_ROOT:-/opt/android-sdk}"
API="${PHONE_EMU_API:-33}"
TAG="${PHONE_EMU_TAG:-google_apis_playstore}"
IMG="system-images;android-${API};${TAG};x86_64"
CMDLINE_URL="https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip"
GOST_FALLBACK="https://github.com/go-gost/gost/releases/download/v3.0.0/gost_3.0.0_linux_amd64.tar.gz"

echo "🖥  Sunucu: $(uname -m), $(nproc) çekirdek, $(free -g | awk '/Mem:/{print $2}') GB RAM"
[ "$(uname -m)" = "x86_64" ] || { echo "❌ Emülatör için x86_64 sunucu gerekli"; exit 1; }
if [ ! -e /dev/kvm ]; then
  echo "❌ /dev/kvm yok: sunucuda sanallaştırma (KVM / nested) kapalı, emülatör çalışmaz."
  echo "   Sağlayıcıdan 'nested virtualization / VT-x' açmasını iste."
  exit 1
fi
echo "   ✓ KVM var"

# Ubuntu ilk açılışta arka planda güncelleme yapıyorsa bitmesini bekle
while fuser /var/lib/dpkg/lock-frontend >/dev/null 2>&1; do echo "⏳ Sistem güncellemesi bitmesi bekleniyor..."; sleep 10; done

echo "📦 Paketler kuruluyor (Java, emülatör kütüphaneleri)..."
apt-get update -y >/dev/null
apt-get install -y ca-certificates curl unzip iptables psmisc openjdk-17-jre-headless >/dev/null
LIBS="libpulse0 libgl1 libegl1 libnss3 libxcomposite1 libxcursor1 libxi6 libxtst6 libxdamage1 libxrandr2
  libxkbfile1 libxkbcommon0 libxkbcommon-x11-0 libasound2 libbsd0 libdbus-1-3 libdrm2 libgbm1
  libfontconfig1 libx11-xcb1 libxcb-cursor0"
if ! apt-get install -y $LIBS >/dev/null 2>&1; then
  for p in $LIBS; do apt-get install -y "$p" >/dev/null 2>&1 || apt-get install -y "${p}t64" >/dev/null 2>&1 || echo "   (atlandı: $p)"; done
fi
# /dev/kvm kvm grubuna ait olsun (telefon kullanıcıları bu gruba eklenir)
getent group kvm >/dev/null || groupadd --system kvm
chgrp kvm /dev/kvm && chmod 660 /dev/kvm
echo 'KERNEL=="kvm", GROUP="kvm", MODE="0660"' > /etc/udev/rules.d/65-postbot-kvm.rules

if [ ! -x "$SDK/cmdline-tools/latest/bin/sdkmanager" ]; then
  echo "📥 Android komut satırı araçları indiriliyor..."
  tmp="$(mktemp -d)"
  curl -fsSL "$CMDLINE_URL" -o "$tmp/cl.zip"
  mkdir -p "$SDK/cmdline-tools"
  unzip -q "$tmp/cl.zip" -d "$tmp"
  rm -rf "$SDK/cmdline-tools/latest"
  mv "$tmp/cmdline-tools" "$SDK/cmdline-tools/latest"
  rm -rf "$tmp"
fi
SDKM="$SDK/cmdline-tools/latest/bin/sdkmanager"
echo "📜 Lisanslar kabul ediliyor..."
yes | "$SDKM" --sdk_root="$SDK" --licenses >/dev/null 2>&1 || true
echo "📥 Emülatör ve Android ${API} (Google Play) indiriliyor (~2 GB, birkaç dakika sürebilir)..."
"$SDKM" --sdk_root="$SDK" --install "platform-tools" "emulator" "$IMG" | grep -vE '^\[|^$' || true
[ -x "$SDK/emulator/emulator" ] || { echo "❌ Emülatör kurulamadı"; exit 1; }
[ -d "$SDK/system-images/android-${API}/${TAG}/x86_64" ] || { echo "❌ Android sistemi indirilemedi"; exit 1; }
chmod -R a+rX "$SDK"
ln -sf "$SDK/platform-tools/adb" /usr/local/bin/adb
# eski (apt) adb ile karışmasın
if dpkg -s adb >/dev/null 2>&1; then apt-get remove -y adb >/dev/null 2>&1 || true; fi
adb kill-server >/dev/null 2>&1 || true
echo "   ✓ Emülatör: $("$SDK/emulator/emulator" -version 2>/dev/null | head -1)"

if [ ! -x /usr/local/bin/gost ]; then
  echo "📥 Proxy köprüsü (gost) indiriliyor..."
  url="$(curl -fsSL https://api.github.com/repos/go-gost/gost/releases/latest 2>/dev/null \
        | grep -oE '"browser_download_url": *"[^"]*linux_amd64\.tar\.gz"' | head -1 | sed -E 's/.*"(https[^"]+)"/\1/')" || true
  [ -n "$url" ] || url="$GOST_FALLBACK"
  tmp="$(mktemp -d)"
  curl -fsSL "$url" -o "$tmp/gost.tgz"
  tar xzf "$tmp/gost.tgz" -C "$tmp"
  install -m 755 "$(find "$tmp" -type f -name gost | head -1)" /usr/local/bin/gost
  rm -rf "$tmp"
fi
echo "   ✓ gost: $(/usr/local/bin/gost -V 2>&1 | head -1)"

echo "🐍 Python paketi (uiautomator2) kuruluyor..."
"$REPO_DIR/.venv/bin/pip" install -q -r requirements-phone.txt

mkdir -p /var/lib/postbot-phones "$REPO_DIR/data/phones/apk"
chmod 755 /var/lib/postbot-phones
systemctl restart postbot 2>/dev/null || true

echo
echo "✅ Telefon modu (Android emülatörü) hazır."
echo "👉 Panel → Hesaplar → Proxy'yi yaz → '📱 Telefonla ekle'."
echo "👉 İlk seferde telefon ekranından Instagram APK'sını yükle (x86_64 ya da arm64 sürümü)."
echo "👉 Aynı anda rahat çalışan telefon sayısı: ~$(( $(free -g | awk '/Mem:/{print $2}') / 5 )) (telefon başına 4 GB RAM, 4 çekirdek)"
