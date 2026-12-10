#!/bin/sh
# PostgreSQL zaxira nusxasi. Cron misoli (har kuni 03:30):
#   30 3 * * * cd /opt/abdulloh_nexus && ./scripts/backup.sh >> logs/backup.log 2>&1
set -e
cd "$(dirname "$0")/.."
. ./.env
mkdir -p backups
FILE="backups/nexus_$(date +%Y%m%d_%H%M%S).sql.gz"
docker compose exec -T postgres pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --no-owner | gzip > "$FILE"
echo "✅ Zaxira yaratildi: $FILE"
# 14 kundan eski zaxiralarni o'chirish
find backups -name 'nexus_*.sql.gz' -mtime +14 -delete
