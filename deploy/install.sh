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

# instagrapi Python 3.11+ ister. Sistemde yoksa (ör. Ubuntu 22.04'te 3.10 var) 3.11 kurulur.
find_py() {
  for c in python3.13 python3.12 python3.11 python3; do
    if command -v "$c" >/dev/null && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'; then
      echo "$c"; return 0
    fi
  done
  return 1
}
PY="$(find_py || true)"
if [ -z "$PY" ]; then
  echo "🐍 Python 3.11 kuruluyor (sistemdeki sürüm eski)..."
  apt-get install -y software-properties-common >/dev/null
  add-apt-repository -y ppa:deadsnakes/ppa >/dev/null
  apt-get update -y >/dev/null
  apt-get install -y python3.11 python3.11-venv >/dev/null
  PY=python3.11
fi
echo "🐍 Python ortamı hazırlanıyor ($($PY --version))..."
# eski/yanlış sürümle kurulmuş ortam varsa sil
if [ -d .venv ] && ! .venv/bin/python -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
  rm -rf .venv
fi
[ -d .venv ] || "$PY" -m venv .venv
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
TimeoutStopSec=20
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
