#!/bin/sh
# Baza tayyor bo'lguncha kutib, migratsiyalarni qo'llab, botni ishga tushiradi.
set -e

echo "⏳ Migratsiyalar qo'llanmoqda..."
attempt=0
until alembic upgrade head; do
  attempt=$((attempt + 1))
  if [ "$attempt" -ge 15 ]; then
    echo "❌ Ma'lumotlar bazasiga ulanib bo'lmadi"
    exit 1
  fi
  echo "   Baza hali tayyor emas, 3 soniyadan so'ng qayta urinish ($attempt/15)..."
  sleep 3
done
echo "✅ Migratsiyalar tayyor"

exec "$@"
