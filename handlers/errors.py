"""Global xatolarni ushlash: logga yozish, bazaga saqlash, foydalanuvchiga do'stona xabar."""
from __future__ import annotations

import logging

from aiogram import Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import ErrorEvent

from database.database import session_maker
from locales import t
from services.admin_service import save_error

logger = logging.getLogger(__name__)
router = Router(name="errors")


@router.errors()
async def global_error_handler(event: ErrorEvent, **data: object) -> bool:
    exc = event.exception
    update = event.update

    # Zararsiz Telegram xatolari
    if isinstance(exc, TelegramBadRequest) and (
        "message is not modified" in str(exc) or "query is too old" in str(exc)
    ):
        return True

    user_id = None
    lang = str(data.get("lang") or "uz")
    target = None
    if update.message and update.message.from_user:
        user_id = update.message.from_user.id
        target = update.message
    elif update.callback_query:
        user_id = update.callback_query.from_user.id
        target = update.callback_query

    logger.exception("Update %s ni qayta ishlashda xato (user=%s)", update.update_id, user_id, exc_info=exc)
    await save_error(session_maker, user_id, type(exc).__name__, str(exc))

    try:
        if target is not None:
            if update.callback_query:
                await update.callback_query.answer(t(lang, "error_generic"), show_alert=True)
            elif update.message:
                await update.message.answer(t(lang, "error_generic"))
    except Exception:
        pass
    return True
