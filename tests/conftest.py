"""Testlar uchun xavfsiz muhit o'zgaruvchilari (haqiqiy token kerak emas)."""
import os

os.environ.setdefault("BOT_TOKEN", "123456:TEST_TOKEN_FOR_UNIT_TESTS_ONLY_xxxxxxxxxx")
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("ADMIN_IDS", "1")
os.environ.setdefault("LOG_DIR", "/tmp/nexus-test-logs")
