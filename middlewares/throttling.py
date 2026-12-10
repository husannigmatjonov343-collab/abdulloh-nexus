"""Rate limiting / anti-spam.

Redis sozlangan bo'lsa — barcha bot nusxalari uchun umumiy limit (SET NX PX),
aks holda jarayon ichidagi xotira ishlatiladi.
"""
from __future__ import annotations

import logging
import time
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject, Update, User

logger = logging.getLogger(__name__)


class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self, rate: float = 0.6, redis: Any | None = None, admin_ids: frozenset[int] = frozenset()) -> None:
        self.rate = rate
        self.redis = redis
        self.admin_ids = admin_ids
        self._local: dict[int, float] = {}
        self._warned: dict[int, float] = {}
        self._last_cleanup = time.monotonic()

    async def _is_throttled(self, user_id: int) -> bool:
        if self.redis is not None:
            try:
                ok = await self.redis.set(f"nexus:throttle:{user_id}", "1", px=int(self.rate * 1000), nx=True)
                return not ok
            except Exception:  # Redis vaqtincha ishlamasa — lokal rejim
                logger.warning("Redis throttling ishlamadi, lokal rejimga o'tildi")
        now = time.monotonic()
        if now - self._last_cleanup > 60:
            cutoff = now - 60
            self._local = {k: v for k, v in self._local.items() if v > cutoff}
            self._warned = {k: v for k, v in self._warned.items() if v > cutoff}
            self._last_cleanup = now
        last = self._local.get(user_id, 0.0)
        if now - last < self.rate:
            return True
        self._local[user_id] = now
        return False

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user: User | None = data.get("event_from_user")
        if user is None or user.id in self.admin_ids:
            return await handler(event, data)

        if await self._is_throttled(user.id):
            inner = event.event if isinstance(event, Update) else event
            if isinstance(inner, CallbackQuery):
                try:
                    await inner.answer("⏳ Sekinroq... / Помедленнее / Slow down", show_alert=False)
                except Exception:
                    pass
            elif isinstance(inner, Message):
                now = time.monotonic()
                if now - self._warned.get(user.id, 0) > 10:
                    self._warned[user.id] = now
                    try:
                        await inner.answer("⏳ Iltimos, biroz sekinroq yozing.")
                    except Exception:
                        pass
            return None
        return await handler(event, data)
