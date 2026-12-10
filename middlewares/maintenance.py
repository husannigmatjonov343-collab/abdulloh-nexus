"""Texnik rejim: yoqilganda faqat adminlar botdan foydalana oladi."""
from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject, Update

from locales import t
from services import settings_service


class MaintenanceMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        session = data.get("session")
        if session is None or data.get("is_admin"):
            return await handler(event, data)
        if not await settings_service.is_maintenance(session):
            return await handler(event, data)

        lang = data.get("lang", "uz")
        inner = event.event if isinstance(event, Update) else event
        try:
            if isinstance(inner, CallbackQuery):
                await inner.answer(t(lang, "maintenance"), show_alert=True)
            elif isinstance(inner, Message):
                await inner.answer(t(lang, "maintenance"))
        except Exception:
            pass
        return None
