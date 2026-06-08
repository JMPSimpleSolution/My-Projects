#!/usr/bin/env bash
set -euo pipefail
SRC=${1:-/opt/selfhosted-app/backend/data/app.db}
DEST=${2:-/opt/selfhosted-app/backups}
mkdir -p "$DEST"
cp "$SRC" "$DEST/app-$(date +%Y%m%d-%H%M%S).db"
find "$DEST" -type f -name 'app-*.db' -mtime +30 -delete
