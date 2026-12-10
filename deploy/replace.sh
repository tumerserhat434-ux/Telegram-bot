#!/usr/bin/env bash
# Eski botu kaldırıp Reels Zamanlayıcı'yı kurar. ESKİ BOTUN KLASÖRÜNDEYKEN çalıştır:
#   bash <(curl -fsSL https://raw.githubusercontent.com/tumerserhat434-ux/Telegram-bot/claude/eager-darwin-jq31d5/deploy/replace.sh)
# Eski klasör silinmez, ~/eski-bot-yedek-TARİH olarak saklanır.
set -euo pipefail
REPO=https://github.com/tumerserhat434-ux/Telegram-bot.git
BRANCH=claude/eager-darwin-jq31d5
NEW_DIR="$HOME/reelsplanner"
OLD="$(pwd -P)"

[ "$(id -u)" -eq 0 ] || { echo "❌ root olarak çalıştır (sudo -i)"; exit 1; }
case "$OLD" in
  /|/root|/home|/etc|/usr|/var|/opt|"$HOME") echo "❌ Önce eski botun klasörüne gir (örnek: cd ~/Telegram-bot), sonra tekrar çalıştır."; exit 1;;
esac
[ -f "$OLD/.env" ] || { echo "❌ $OLD içinde .env yok, burası bir bot klasörü değil gibi. Eski botun klasörüne gir."; exit 1; }
[ "$OLD" != "$NEW_DIR" ] || { echo "ℹ️ Zaten yeni bot klasöründesin. Güncellemek için: git pull && systemctl restart reelsplanner"; exit 0; }
[ ! -e "$NEW_DIR" ] || { echo "❌ $NEW_DIR zaten var. Yeni bot kurulu olabilir: cd $NEW_DIR"; exit 1; }

OLD_TOKEN="$(grep -E '^TELEGRAM_TOKEN=' "$OLD/.env" | head -1 | cut -d= -f2- || true)"
OLD_ADMIN="$(grep -E '^ADMIN_IDS=' "$OLD/.env" | head -1 | cut -d= -f2- || true)"

echo "📁 Eski bot klasörü: $OLD"
read -rp "Bu bot kaldırılıp yerine Reels Zamanlayıcı kurulsun mu? (e/h): " OK
[[ "$OK" =~ ^[eEyY] ]] || { echo "İptal edildi."; exit 0; }

USE_OLD=h
if [ -n "$OLD_TOKEN" ]; then
  read -rp "Telegram'da AYNI botu mu kullanalım (eski token)? Yeni bot açtıysan 'h' de. (e/h): " USE_OLD
fi

echo "⏹ Eski botun servisi durduruluyor..."
FOUND=0
for f in /etc/systemd/system/*.service; do
  [ -f "$f" ] || continue
  if grep -qE "^WorkingDirectory=$OLD/?$" "$f"; then
    name="$(basename "$f" .service)"
    echo "   → $name"
    systemctl stop "$name" || true
    systemctl disable -q "$name" || true
    rm -f "$f"
    FOUND=1
  fi
done
systemctl daemon-reload
[ "$FOUND" = 1 ] || echo "   (servis bulunamadı; screen/tmux ile çalışıyorsa onu kendin kapat)"
# Servis dışında elle başlatılmış kopya kaldıysa onu da kapat
pkill -f "$OLD/.venv/bin/python" 2>/dev/null || true

BACKUP="$HOME/eski-bot-yedek-$(date +%Y%m%d-%H%M)"
cd "$HOME"
mv "$OLD" "$BACKUP"
echo "📦 Eski klasör yedeklendi: $BACKUP"

echo "⬇️ Yeni bot indiriliyor..."
git clone -q -b "$BRANCH" "$REPO" "$NEW_DIR"
cd "$NEW_DIR"
if [[ "$USE_OLD" =~ ^[eEyY] ]]; then
  cp .env.example .env
  sed -i "s|^TELEGRAM_TOKEN=.*|TELEGRAM_TOKEN=$OLD_TOKEN|; s|^ADMIN_IDS=.*|ADMIN_IDS=$OLD_ADMIN|" .env
  echo "🔑 Eski token ve Telegram ID'n kullanıldı."
fi
[ -n "${REPLACE_SKIP_INSTALL:-}" ] || bash deploy/install.sh
echo
echo "🗑 Her şey yolundaysa birkaç gün sonra yedeği silebilirsin:  rm -rf $BACKUP"
