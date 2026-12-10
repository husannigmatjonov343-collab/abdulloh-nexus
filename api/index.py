"""ABDULLOH NEXUS — Vercel serverless kirish nuqtasi (webhook rejimi).

Vercel bu faylni https://<loyiha>.vercel.app/api manzilida Python funksiyasi sifatida ishga tushiradi.

  POST /api                    — Telegram webhook (X-Telegram-Bot-Api-Secret-Token bilan himoyalangan)
  GET  /api?setup=<SECRET>     — bir martalik sozlash: migratsiyalar, ma'lumotnomalar, webhook, buyruqlar
  GET  /api                    — holat tekshiruvi (health)

Lokal kompyuterda yoki VPS'da bot avvalgidek `python bot.py` bilan ishlaydi — bu fayl faqat Vercel uchun.
"""
from __future__ import annotations

import asyncio
import hmac
import json
import logging
import os
import sys
from pathlib import Path
from urllib.parse import parse_qs

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.environ.setdefault("SERVERLESS_MODE", "1")

from aiogram import Bot  # noqa: E402
from aiogram.client.default import DefaultBotProperties  # noqa: E402
from aiogram.enums import ParseMode  # noqa: E402
from aiogram.fsm.storage.memory import MemoryStorage  # noqa: E402
from aiogram.types import Update  # noqa: E402

from config import settings  # noqa: E402
from utils.logging_config import SecretFilter, setup_logging  # noqa: E402

setup_logging(
    settings.log_level,
    settings.log_dir,
    secrets=[settings.bot_token.get_secret_value(), settings.ai_api_key.get_secret_value(),
             settings.webhook_secret.get_secret_value()],
    file_logging=False,
)

from bot import build_dispatcher, set_commands  # noqa: E402
from database.database import ping_database, session_maker  # noqa: E402
from database.repositories import seed_reference_data  # noqa: E402
from utils.serverless import LoopAwareRedisStorage, LoopLocalRedis  # noqa: E402

logger = logging.getLogger("nexus.vercel")

_redis = LoopLocalRedis(settings.redis_url) if settings.redis_url else None
if _redis is None:
    logger.warning("REDIS_URL berilmagan — FSM holatlari so'rovlar orasida saqlanmasligi mumkin. Upstash Redis ulang!")
_storage = LoopAwareRedisStorage(_redis) if _redis else MemoryStorage()
dp = build_dispatcher(_storage, _redis)


def _new_bot() -> Bot:
    return Bot(
        token=settings.bot_token.get_secret_value(),
        default=DefaultBotProperties(parse_mode=ParseMode.HTML, link_preview_is_disabled=True),
    )


def _secret() -> str:
    return settings.webhook_secret.get_secret_value()


def _safe_equal(a: str | None, b: str) -> bool:
    return bool(a) and bool(b) and hmac.compare_digest(a.encode(), b.encode())


# ------------------------------------------------------------------ webhook
async def _process_update(data: dict) -> None:
    update_id = data.get("update_id")
    # Telegram qayta yuborgan update ikki marta bajarilmasin
    if _redis is not None and isinstance(update_id, int):
        try:
            fresh = await _redis.set(f"nexus:upd:{update_id}", "1", ex=3600, nx=True)
            if not fresh:
                return
        except Exception:
            logger.warning("Redis'da update dublikatini tekshirib bo'lmadi")
    bot = _new_bot()
    try:
        update = Update.model_validate(data, context={"bot": bot})
        await dp.feed_update(bot, update)
    finally:
        await bot.session.close()


# ------------------------------------------------------------------ setup
def _run_migrations() -> None:
    from alembic import command
    from alembic.config import Config

    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(ROOT / "migrations"))
    command.upgrade(cfg, "head")


def _public_base_url(host: str | None) -> str:
    if settings.webhook_base_url:
        return settings.webhook_base_url.rstrip("/")
    prod = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL")
    if prod:
        return "https://" + prod.strip("/")
    return f"https://{host}" if host else ""


async def _setup(host: str | None) -> tuple[int, dict]:
    if settings.is_sqlite:
        return 500, {"ok": False, "error": "Vercel'da SQLite ishlamaydi. DATABASE_URL ga Neon PostgreSQL manzilini qo'ying."}
    steps: list[str] = []
    await asyncio.to_thread(_run_migrations)  # alembic o'z event loop'ini alohida oqimda ochadi
    steps.append("migrations: ok")
    async with session_maker() as session:
        await seed_reference_data(session)
    steps.append("reference data: ok")

    base = _public_base_url(host)
    if not base:
        return 500, {"ok": False, "error": "Domen aniqlanmadi. WEBHOOK_BASE_URL ni kiriting.", "steps": steps}
    webhook_url = base + "/api"
    bot = _new_bot()
    try:
        await bot.set_webhook(
            webhook_url,
            secret_token=_secret(),
            allowed_updates=dp.resolve_used_update_types(),
            drop_pending_updates=True,
        )
        steps.append("webhook: ok")
        await set_commands(bot)
        steps.append("commands: ok")
        me = await bot.get_me()
        info = await bot.get_webhook_info()
    finally:
        await bot.session.close()
    return 200, {
        "ok": True,
        "bot": f"@{me.username}",
        "link": f"https://t.me/{me.username}",
        "webhook": info.url,
        "pending_updates": info.pending_update_count,
        "steps": steps,
    }


# ------------------------------------------------------------------ ASGI
async def _read_body(receive) -> bytes:
    body = b""
    while True:
        message = await receive()
        body += message.get("body", b"")
        if not message.get("more_body"):
            return body


async def _respond(send, status: int, payload: dict) -> None:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    await send({
        "type": "http.response.start",
        "status": status,
        "headers": [(b"content-type", b"application/json; charset=utf-8"), (b"cache-control", b"no-store")],
    })
    await send({"type": "http.response.body", "body": data})


async def app(scope, receive, send) -> None:
    if scope["type"] == "lifespan":
        while True:
            message = await receive()
            if message["type"] == "lifespan.startup":
                await send({"type": "lifespan.startup.complete"})
            elif message["type"] == "lifespan.shutdown":
                await send({"type": "lifespan.shutdown.complete"})
                return
    if scope["type"] != "http":
        return

    method = scope.get("method", "GET").upper()
    headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope.get("headers", [])}
    query = parse_qs((scope.get("query_string") or b"").decode("utf-8", "ignore"))

    if not _secret():
        await _respond(send, 500, {"ok": False, "error": "WEBHOOK_SECRET o'rnatilmagan (Vercel → Settings → Environment Variables)."})
        return

    if method == "POST":
        if not _safe_equal(headers.get("x-telegram-bot-api-secret-token"), _secret()):
            await _respond(send, 403, {"ok": False})
            return
        body = await _read_body(receive)
        try:
            data = json.loads(body or b"{}")
            await _process_update(data)
        except Exception:
            # Telegram cheksiz qayta yubormasligi uchun baribir 200 qaytaramiz; xato logda qoladi
            logger.exception("Webhook update'ni qayta ishlashda xato")
        await _respond(send, 200, {"ok": True})
        return

    if method == "GET" and "setup" in query:
        if not _safe_equal(query["setup"][0], _secret()):
            await _respond(send, 403, {"ok": False, "error": "Noto'g'ri setup kaliti"})
            return
        try:
            status, payload = await _setup(headers.get("x-forwarded-host") or headers.get("host"))
        except Exception as exc:
            logger.exception("Setup xatosi")
            redactor = SecretFilter([settings.bot_token.get_secret_value(), _secret()])
            status, payload = 500, {"ok": False, "error": redactor._redact(f"{type(exc).__name__}: {exc}")[:500]}
        await _respond(send, status, payload)
        return

    if method in ("GET", "HEAD"):
        db_ok = await ping_database()
        await _respond(send, 200 if db_ok else 503,
                       {"ok": db_ok, "service": "ABDULLOH NEXUS", "mode": "vercel-webhook", "database": db_ok,
                        "redis": _redis is not None})
        return

    await _respond(send, 405, {"ok": False})
