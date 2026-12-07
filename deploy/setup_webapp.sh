#!/usr/bin/env bash
# Telegram Mini App panelini HTTPS ile yayına alır.
# Alan adı gerekmez: sunucu IP'si için ücretsiz <ip>.sslip.io adresi ve
# Caddy ile otomatik Let's Encrypt sertifikası kullanılır.
# Kullanım (repo klasöründe, root olarak):  bash deploy/setup_webapp.sh
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a  # kurulumda soru sorma
cd "$(dirname "$0")/.."
REPO_DIR="$(pwd)"

[ "$(id -u)" -eq 0 ] || { echo "❌ root olarak çalıştır"; exit 1; }
[ -f .env ] || { echo "❌ .env bulunamadı ($REPO_DIR)"; exit 1; }

echo "🌐 Sunucu IP adresi bulunuyor..."
IP="$(curl -4 -s --max-time 10 https://api.ipify.org || true)"
[ -n "$IP" ] || IP="$(hostname -I | awk '{print $1}')"
DOMAIN="${IP//./-}.sslip.io"
PORT="$(grep -E "^WEB_PORT=" .env | cut -d= -f2 | tr -d "[:space:]")"; PORT="${PORT:-8080}"
URL="https://$DOMAIN"
echo "   IP: $IP  →  $URL"

if ! command -v caddy >/dev/null; then
  echo "📦 Caddy (HTTPS sunucusu) kuruluyor..."
  apt-get install -y debian-keyring debian-archive-keyring apt-transport-https curl gnupg >/dev/null
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --batch --yes --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' > /etc/apt/sources.list.d/caddy-stable.list
  apt-get update >/dev/null
  apt-get install -y caddy >/dev/null
fi

cat > /etc/caddy/Caddyfile <<CADDY
$DOMAIN {
    encode gzip
    reverse_proxy 127.0.0.1:$PORT
}
CADDY

if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then
  ufw allow 80/tcp >/dev/null; ufw allow 443/tcp >/dev/null
fi

echo "📝 .env güncelleniyor..."
sed -i '/^WEBAPP_URL=/d' .env
echo "WEBAPP_URL=$URL" >> .env

echo "📦 Python paketleri güncelleniyor..."
"$REPO_DIR/.venv/bin/pip" install -q -r requirements.txt

systemctl restart caddy
systemctl restart postbot 2>/dev/null || echo "⚠️ postbot servisi bulunamadı, botu elle yeniden başlat."

echo "🔐 HTTPS sertifikası alınıyor (en fazla 1-2 dk)..."
for i in $(seq 1 40); do
  code="$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 "$URL/" || true)"
  if [ "$code" = "200" ]; then
    echo
    echo "✅ Panel hazır: $URL"
    echo "👉 Telegram'da botu kapatıp aç: sol alttaki 'Panel' butonuna ya da /panel komutuna dokun."
    exit 0
  fi
  sleep 3; printf "."
done
echo
echo "⚠️ Panel adresine ulaşılamadı. Kontrol için:  journalctl -u caddy -n 30 --no-pager"
echo "   (VPS firmanın panelinde 80 ve 443 portlarının açık olduğundan emin ol.)"
exit 1
