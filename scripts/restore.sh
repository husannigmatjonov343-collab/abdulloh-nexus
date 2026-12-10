#!/bin/sh
# Zaxiradan tiklash:  ./scripts/restore.sh backups/nexus_YYYYMMDD_HHMMSS.sql.gz
# DIQQAT: joriy ma'lumotlar ustidan yoziladi!
set -e
cd "$(dirname "$0")/.."
. ./.env
[ -f "$1" ] || { echo "Foydalanish: $0 <zaxira.sql.gz>"; exit 1; }
docker compose stop bot
gunzip -c "$1" | docker compose exec -T postgres psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"
docker compose start bot
echo "✅ Tiklandi: $1"
