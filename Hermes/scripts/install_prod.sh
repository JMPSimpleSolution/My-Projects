#!/usr/bin/env bash
set -euo pipefail

APP_DIR=/opt/selfhosted-app

if ! id selfhosted >/dev/null 2>&1; then
  sudo useradd --system --create-home --shell /usr/sbin/nologin selfhosted
fi

sudo mkdir -p "$APP_DIR"
sudo rsync -a --delete ./ "$APP_DIR/"
sudo chown -R selfhosted:selfhosted "$APP_DIR"

cd "$APP_DIR/backend"
sudo -u selfhosted python3 -m venv .venv
sudo -u selfhosted .venv/bin/pip install -r requirements.txt
if [ ! -f .env ]; then sudo -u selfhosted cp .env.example .env; fi
sudo -u selfhosted .venv/bin/python -m app.seed

cd "$APP_DIR/frontend"
npm install
npm run build
sudo chown -R selfhosted:selfhosted "$APP_DIR/frontend"

sudo cp "$APP_DIR/deploy/systemd/selfhosted-backend.service" /etc/systemd/system/selfhosted-backend.service
sudo systemctl daemon-reload
sudo systemctl enable --now selfhosted-backend

echo "Backend installed. Configure Nginx using deploy/nginx/selfhosted-app.conf."
