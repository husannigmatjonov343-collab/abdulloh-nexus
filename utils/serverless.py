"""Serverless (Vercel) uchun yordamchilar.

Serverless platformada bitta Python jarayoni bir nechta so'rovga xizmat qilishi,
lekin har safar boshqa event loop'da ishlashi mumkin. Redis ulanishlari loop'ga
bog'langani uchun, mijoz joriy loop'ga qarab qayta yaratiladi.
"""
from __future__ import annotations

import asyncio
from typing import Any

from aiogram.fsm.state import State
from aiogram.fsm.storage.base import BaseStorage, StorageKey
from aiogram.fsm.storage.redis import RedisStorage


class LoopLocalRedis:
    """Joriy event loop uchun redis.asyncio mijozini saqlaydi."""

    def __init__(self, url: str) -> None:
        self.url = url
        self._client: Any = None
        self._loop: asyncio.AbstractEventLoop | None = None

    def client(self) -> Any:
        loop = asyncio.get_running_loop()
        if self._client is None or self._loop is not loop:
            from redis.asyncio import Redis

            self._client = Redis.from_url(self.url)
            self._loop = loop
        return self._client

    async def set(self, *args: Any, **kwargs: Any) -> Any:
        return await self.client().set(*args, **kwargs)

    async def aclose(self) -> None:
        if self._client is not None:
            try:
                await self._client.aclose()
            except Exception:
                pass
            self._client = None


class LoopAwareRedisStorage(BaseStorage):
    """aiogram FSM storage: har bir loop uchun o'z RedisStorage'i."""

    def __init__(self, holder: LoopLocalRedis) -> None:
        self.holder = holder
        self._storage: RedisStorage | None = None
        self._client: Any = None

    def _current(self) -> RedisStorage:
        client = self.holder.client()
        if self._storage is None or self._client is not client:
            self._storage = RedisStorage(redis=client)
            self._client = client
        return self._storage

    async def set_state(self, key: StorageKey, state: str | State | None = None) -> None:
        await self._current().set_state(key, state)

    async def get_state(self, key: StorageKey) -> str | None:
        return await self._current().get_state(key)

    async def set_data(self, key: StorageKey, data: Any) -> None:
        await self._current().set_data(key, data)

    async def get_data(self, key: StorageKey) -> dict[str, Any]:
        return await self._current().get_data(key)

    async def close(self) -> None:
        await self.holder.aclose()
