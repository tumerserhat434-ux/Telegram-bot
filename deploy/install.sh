#!/usr/bin/env bash
# Reels Zamanlayıcı kurulumu: Python ortamı, ffmpeg, systemd servisi ve HTTPS panel.
# Eski botlarla aynı sunucuda çalışır: ayrı servis (reelsplanner), ayrı port (8090)
# ve ayrı panel adresi (planner.<ip>.sslip.io). Eski Caddy ayarları silinmez.
# Kullanım (repo klasöründe, root olarak):  bash deploy/install.sh
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a
cd "$(dirname "$0")/.."
REPO_DIR="$(pwd)"
SERVICE=reelsplanner

[ "$(id -u)" -eq 0 ] || { echo "❌ root olarak çalıştır"; exit 1; }

if [ ! -f .env ]; then
  echo "📝 İlk kurulum: birkaç bilgi lazım."
  read -rp "BotFather'dan aldığın YENİ botun token'ı: " TOKEN
  read -rp "Telegram ID'n (@userinfobot'tan): " ADMIN
  cp .env.example .env
  sed -i "s|^TELEGRAM_TOKEN=.*|TELEGRAM_TOKEN=$TOKEN|; s|^ADMIN_IDS=.*|ADMIN_IDS=$ADMIN|" .env
fi
PORT="$(grep -E '^WEB_PORT=' .env | cut -d= -f2 || true)"; PORT="${PORT:-8090}"

echo "📦 Sistem paketleri (python, ffmpeg)..."
apt-get update -qq >/dev/null
apt-get install -y -qq python3 python3-venv python3-pip ffmpeg curl tzdata fonts-dejavu-core >/dev/null

echo "🐍 Python ortamı..."
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt

echo "⚙️ Servis ($SERVICE)..."
cat > /etc/systemd/system/$SERVICE.service <<UNIT
[Unit]
Description=Reels Zamanlayici Telegram Botu
After=network-online.target
Wants=network-online.target

[Service]
WorkingDirectory=$REPO_DIR
ExecStart=$REPO_DIR/.venv/bin/python -m bot.main
Restart=always
RestartSec=10
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable -q $SERVICE

echo "🌐 Panel adresi..."
IP="$(curl -4 -s --max-time 10 https://api.ipify.org || true)"
[ -n "$IP" ] || IP="$(hostname -I | awk '{print $1}')"
DOMAIN="planner.${IP//./-}.sslip.io"
URL="https://$DOMAIN"

if ! command -v caddy >/dev/null; then
  echo "📦 Caddy (HTTPS) kuruluyor..."
  apt-get install -y -qq debian-keyring debian-archive-keyring apt-transport-https gnupg >/dev/null
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --batch --yes --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' > /etc/apt/sources.list.d/caddy-stable.list
  apt-get update -qq >/dev/null
  apt-get install -y -qq caddy >/dev/null
  : > /etc/caddy/Caddyfile
fi
if ! grep -q "$DOMAIN" /etc/caddy/Caddyfile 2>/dev/null; then
  cat >> /etc/caddy/Caddyfile <<CADDY

$DOMAIN {
    encode gzip
    request_body {
        max_size 1GB
    }
    reverse_proxy 127.0.0.1:$PORT
}
CADDY
fi
if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then
  ufw allow 80/tcp >/dev/null; ufw allow 443/tcp >/dev/null
fi
sed -i '/^WEBAPP_URL=/d' .env
echo "WEBAPP_URL=$URL" >> .env

systemctl reload caddy 2>/dev/null || systemctl restart caddy
systemctl restart $SERVICE

echo "🔐 HTTPS sertifikası alınıyor (1-2 dk)..."
for i in $(seq 1 40); do
  code="$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 "$URL/" || true)"
  if [ "$code" = "200" ]; then
    echo
    echo "✅ Kurulum tamam! Panel: $URL"
    echo "👉 Telegram'da yeni bota /start yaz, sol alttaki 'Panel' butonuna dokun."
    echo "   Loglar: journalctl -u $SERVICE -f"
    exit 0
  fi
  sleep 3; printf "."
done
echo
echo "⚠️ Panele ulaşılamadı. Kontrol: journalctl -u caddy -n 30 --no-pager  ve  journalctl -u $SERVICE -n 50 --no-pager"
echo "   (VPS panelinde 80 ve 443 portlarının açık olduğundan emin ol.)"
exit 1
