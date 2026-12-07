#!/usr/bin/env bash
# Botu VPS'e tek komutla kurar ve 7/24 çalışan bir servis yapar.
# Kullanım (repo klasöründe, root olarak):  bash deploy/install.sh
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a  # kurulumda soru sorma
cd "$(dirname "$0")/.."
REPO_DIR="$(pwd)"
SERVICE=postbot

[ "$(id -u)" -eq 0 ] || { echo "❌ root olarak çalıştır (sudo -i)"; exit 1; }

echo "📦 Sistem paketleri kuruluyor..."
apt-get update -y >/dev/null
apt-get install -y python3 python3-venv python3-pip git curl >/dev/null

python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' \
  || { echo "❌ Python 3.10 veya üstü gerekli (Ubuntu 22.04+ önerilir)"; exit 1; }

echo "🐍 Python ortamı hazırlanıyor..."
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt

if [ ! -f .env ]; then
  echo
  read -rp "🤖 Telegram bot token (@BotFather): " TOKEN </dev/tty
  read -rp "👤 Telegram ID'n (@userinfobot, birden fazlaysa virgülle): " ADMINS </dev/tty
  cp .env.example .env
  sed -i "s|^TELEGRAM_TOKEN=.*|TELEGRAM_TOKEN=$TOKEN|" .env
  sed -i "s|^ADMIN_IDS=.*|ADMIN_IDS=$ADMINS|" .env
  echo "📝 .env oluşturuldu."
fi

cat > /etc/systemd/system/$SERVICE.service <<UNIT
[Unit]
Description=Instagram Post Yorum Botu
After=network-online.target
Wants=network-online.target

[Service]
WorkingDirectory=$REPO_DIR
ExecStart=$REPO_DIR/.venv/bin/python -m bot.main
Restart=always
RestartSec=5
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
UNIT

systemctl daemon-reload
systemctl enable --now $SERVICE >/dev/null 2>&1
systemctl restart $SERVICE
sleep 3

if systemctl is-active --quiet $SERVICE; then
  echo
  echo "✅ Bot çalışıyor! Telegram'da bota /start yaz."
  echo "👉 Butonlu paneli açmak için:  bash deploy/setup_webapp.sh"
  echo "📜 Loglar:   journalctl -u $SERVICE -f"
  echo "🔁 Yeniden başlat:  systemctl restart $SERVICE"
else
  echo "❌ Bot başlamadı. Hata için:  journalctl -u $SERVICE -n 50 --no-pager"
  exit 1
fi
