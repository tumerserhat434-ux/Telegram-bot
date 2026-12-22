#!/usr/bin/env bash
# 📱 Telefon modu için sunucuyu hazırlar: Docker, adb, binder modülü, Android ve proxy köprüsü imajları.
# Kullanım (repo klasöründe, root olarak):  bash deploy/setup_phones.sh
# Bot ayrıca normal modda çalışmaya devam eder; bu script sadece telefon modunu ekler.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a
cd "$(dirname "$0")/.."
REPO_DIR="$(pwd)"
[ "$(id -u)" -eq 0 ] || { echo "❌ root olarak çalıştır"; exit 1; }

echo "🖥  Sunucu: $(uname -m), $(nproc) çekirdek, $(free -g | awk '/Mem:/{print $2}') GB RAM"
if [ "$(free -m | awk '/Mem:/{print $2}')" -lt 3500 ]; then
  echo "⚠️  RAM az: her telefon ~2-3 GB ister. Yine de devam ediliyor."
fi

echo "📦 Paketler kuruluyor (docker, adb)..."
apt-get update -y >/dev/null
apt-get install -y ca-certificates curl iptables >/dev/null
# emülatör kuruluysa onun adb'si kullanılır: iki farklı adb sürümü birbirinin sunucusunu kapatır
if [ -x /usr/local/bin/adb ] || [ -x /opt/android-sdk/platform-tools/adb ]; then
  echo "   ✓ adb zaten var (Android SDK), apt'tan kurulmuyor"
else
  apt-get install -y adb >/dev/null
fi
if ! command -v docker >/dev/null; then
  apt-get install -y docker.io >/dev/null
fi
systemctl enable --now docker >/dev/null 2>&1 || true

echo "🧩 binder modülü yükleniyor..."
apt-get install -y "linux-modules-extra-$(uname -r)" >/dev/null 2>&1 || true
if ! grep -q binder /proc/filesystems; then
  modprobe binder_linux devices="binder,hwbinder,vndbinder" || {
    echo "❌ binder modülü yüklenemedi. Sunucu çekirdeği Android konteynerini desteklemiyor."; exit 1; }
fi
# yeniden başlatınca da yüklensin
echo "binder_linux" > /etc/modules-load.d/redroid.conf
echo 'options binder_linux devices="binder,hwbinder,vndbinder"' > /etc/modprobe.d/redroid.conf
grep -q binder /proc/filesystems && echo "   ✓ binder hazır"

echo "🐍 Python paketi (uiautomator2) kuruluyor..."
"$REPO_DIR/.venv/bin/pip" install -q -r requirements-phone.txt

IMAGE="${PHONE_IMAGE:-redroid/redroid:12.0.0_64only-latest}"
echo "📥 Android imajı indiriliyor ($IMAGE, ~1-2 GB, biraz sürebilir)..."
docker pull -q "$IMAGE" >/dev/null
echo "📥 Proxy köprüsü imajı indiriliyor..."
docker pull -q gogost/gost:3 >/dev/null

mkdir -p "$REPO_DIR/data/phones/apk"
systemctl restart postbot 2>/dev/null || true

echo
echo "✅ Telefon modu hazır."
echo "👉 Panel → Hesaplar → 🤖 Telefonla ekle (redroid) (sadece proxy yaz)."
echo "👉 İlk seferde telefon ekranından Instagram APK'sını yükle: sunucu işlemcisi $(uname -m) →"
echo "   Instagram'ın $( [ "$(uname -m)" = "x86_64" ] && echo x86_64 || echo arm64-v8a ) sürümünü indir."
