"""Foydalanuvchini avtomatik ro'yxatdan o'tkazish, til va ban tekshiruvi."""
from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject, Update
from aiogram.types import User as TgUser

from database.repositories import get_or_create_user
from locales import normalize_lang, t
from services.admin_service import is_admin


class UserRegistrationMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        tg_user: TgUser | None = data.get("event_from_user")
        session = data.get("session")
        if tg_user is None or tg_user.is_bot or session is None:
            return await handler(event, data)

        user, created = await get_or_create_user(
            session,
            user_id=tg_user.id,
            username=tg_user.username,
            first_name=tg_user.first_name,
            language=normalize_lang(tg_user.language_code),
        )
        data["user"] = user
        data["lang"] = user.language
        data["is_new"] = created
        data["is_admin"] = is_admin(tg_user.id)

        if user.is_banned and not data["is_admin"]:
            inner = event.event if isinstance(event, Update) else event
            text = t(user.language, "banned")
            try:
                if isinstance(inner, CallbackQuery):
                    await inner.answer(text, show_alert=True)
                elif isinstance(inner, Message):
                    await inner.answer(text)
            except Exception:
                pass
            return None
        return await handler(event, data)
