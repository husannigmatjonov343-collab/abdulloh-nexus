"""ABDULLOH NEXUS — kirish nuqtasi.

Ishga tushirish:  python bot.py
Rejimlar:         BOT_MODE=polling (standart) yoki BOT_MODE=webhook
"""
from __future__ import annotations

import asyncio
import logging
import signal
import sys

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ChatType, ParseMode
from aiogram.fsm.storage.base import BaseStorage
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand, BotCommandScopeDefault
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

from config import settings
from database.database import dispose_engine, ping_database, session_maker
from database.repositories import seed_reference_data
from handlers import setup_routers
from middlewares.db_session import DbSessionMiddleware
from middlewares.maintenance import MaintenanceMiddleware
from middlewares.throttling import ThrottlingMiddleware
from middlewares.user_registration import UserRegistrationMiddleware
from services.ai_service import ai_service
from utils.logging_config import setup_logging

logger = logging.getLogger("nexus")

COMMANDS = {
    "uz": [("start", "🚀 Botni ishga tushirish"), ("menu", "🏠 Bosh menyu"), ("profile", "👤 Mening profilim"),
           ("daily", "🎁 Kunlik mukofot"), ("lang", "🌐 Tilni o'zgartirish"), ("help", "ℹ️ Yordam"),
           ("cancel", "✖️ Amalni bekor qilish")],
    "ru": [("start", "🚀 Запустить бота"), ("menu", "🏠 Главное меню"), ("profile", "👤 Мой профиль"),
           ("daily", "🎁 Ежедневная награда"), ("lang", "🌐 Сменить язык"), ("help", "ℹ️ Помощь"),
           ("cancel", "✖️ Отменить действие")],
    "en": [("start", "🚀 Start the bot"), ("menu", "🏠 Main menu"), ("profile", "👤 My profile"),
           ("daily", "🎁 Daily reward"), ("lang", "🌐 Change language"), ("help", "ℹ️ Help"),
           ("cancel", "✖️ Cancel action")],
}


async def build_storage() -> tuple[BaseStorage, object | None]:
    """Redis bo'lsa — RedisStorage (FSM holatlari qayta ishga tushganda saqlanadi)."""
    if settings.redis_url:
        try:
            from aiogram.fsm.storage.redis import RedisStorage
            from redis.asyncio import Redis

            redis = Redis.from_url(settings.redis_url)
            await redis.ping()
            logger.info("Redis ulandi — FSM va throttling Redis'da")
            return RedisStorage(redis=redis), redis
        except Exception as exc:  # Redis bo'lmasa ham bot ishlayveradi
            logger.warning("Redis'ga ulanib bo'lmadi (%s) — MemoryStorage ishlatiladi", type(exc).__name__)
    return MemoryStorage(), None


def build_dispatcher(storage: BaseStorage, redis: object | None) -> Dispatcher:
    dp = Dispatcher(storage=storage)

    # Faqat shaxsiy chatlar
    dp.message.filter(F.chat.type == ChatType.PRIVATE)

    # Middleware tartibi: throttling -> DB sessiya -> ro'yxatdan o'tkazish -> texnik rejim
    dp.update.outer_middleware(ThrottlingMiddleware(settings.throttle_rate, redis, settings.admin_ids))
    dp.update.outer_middleware(DbSessionMiddleware(session_maker))
    dp.update.outer_middleware(UserRegistrationMiddleware())
    dp.update.outer_middleware(MaintenanceMiddleware())

    dp.include_router(setup_routers())
    return dp


async def set_commands(bot: Bot) -> None:
    for lang, commands in COMMANDS.items():
        await bot.set_my_commands(
            [BotCommand(command=c, description=d) for c, d in commands],
            scope=BotCommandScopeDefault(),
            language_code=None if lang == "uz" else lang,
        )


async def health(request: web.Request) -> web.Response:
    db_ok = await ping_database()
    return web.json_response({"status": "ok" if db_ok else "degraded", "database": db_ok},
                             status=200 if db_ok else 503)


async def on_startup(bot: Bot) -> None:
    async with session_maker() as session:
        await seed_reference_data(session)
    await set_commands(bot)
    me = await bot.me()
    logger.info("🚀 ABDULLOH NEXUS ishga tushdi: @%s (rejim: %s)", me.username, settings.bot_mode)
    if not settings.admin_ids:
        logger.warning("ADMIN_IDS bo'sh — admin panel hech kimga ochilmaydi")
    if not settings.ai_enabled:
        logger.warning("AI_API_KEY berilmagan — AI CENTER 'sozlanmagan' holatida ishlaydi")


async def on_shutdown(bot: Bot) -> None:
    logger.info("Bot to'xtatilmoqda...")
    await ai_service.close()
    await dispose_engine()


async def run_polling(bot: Bot, dp: Dispatcher) -> None:
    # Health-check serveri (Docker HEALTHCHECK uchun)
    app = web.Application()
    app.router.add_get("/health", health)
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    site = web.TCPSite(runner, settings.web_host, settings.web_port)
    await site.start()
    logger.info("Health-check: http://%s:%s/health", settings.web_host, settings.web_port)
    try:
        info = await bot.get_webhook_info()
        if info.url:
            logger.warning("Webhook (%s) o'chirilmoqda — polling rejimiga o'tilyapti. "
                           "Vercel'dagi botni qayta yoqish uchun /api?setup=... ni qayta oching.", info.url)
        await bot.delete_webhook(drop_pending_updates=False)
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types(), handle_signals=False)
    finally:
        await runner.cleanup()


async def run_webhook(bot: Bot, dp: Dispatcher) -> None:
    if not settings.webhook_base_url.startswith("https://"):
        raise RuntimeError("Webhook rejimi uchun WEBHOOK_BASE_URL https:// bilan boshlanishi kerak")
    secret = settings.webhook_secret.get_secret_value() or None
    app = web.Application()
    app.router.add_get("/health", health)
    SimpleRequestHandler(dispatcher=dp, bot=bot, secret_token=secret).register(app, path=settings.webhook_path)
    setup_application(app, dp, bot=bot)

    await bot.set_webhook(
        settings.webhook_url,
        secret_token=secret,
        allowed_updates=dp.resolve_used_update_types(),
        drop_pending_updates=False,
    )
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    site = web.TCPSite(runner, settings.web_host, settings.web_port)
    await site.start()
    logger.info("Webhook server: %s:%s%s", settings.web_host, settings.web_port, settings.webhook_path)
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop.set)
        except NotImplementedError:  # Windows
            pass
    try:
        await stop.wait()
    finally:
        await runner.cleanup()


async def main() -> None:
    setup_logging(
        settings.log_level,
        settings.log_dir,
        secrets=[settings.bot_token.get_secret_value(), settings.ai_api_key.get_secret_value()],
        file_logging=not settings.serverless,
    )
    bot = Bot(token=settings.bot_token.get_secret_value(), default=DefaultBotProperties(parse_mode=ParseMode.HTML, link_preview_is_disabled=True))
    storage, redis = await build_storage()
    dp = build_dispatcher(storage, redis)
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    if settings.bot_mode == "webhook":
        # webhook rejimida startup/shutdown setup_application orqali chaqiriladi
        await run_webhook(bot, dp)
    else:
        stop_event = asyncio.Event()
        loop = asyncio.get_running_loop()
        polling = asyncio.create_task(run_polling(bot, dp))
        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                loop.add_signal_handler(sig, stop_event.set)
            except NotImplementedError:
                pass
        stopper = asyncio.create_task(stop_event.wait())
        done, _ = await asyncio.wait({polling, stopper}, return_when=asyncio.FIRST_COMPLETED)
        if stopper in done:
            await dp.stop_polling()
            await polling
        else:
            stopper.cancel()
            polling.result()  # xato bo'lsa — qayta ko'tariladi

    await bot.session.close()
    await storage.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        sys.exit(0)
