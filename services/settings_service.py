"""Bot sozlamalari (bazada saqlanadi, xotirada qisqa muddat keshlanadi)."""
from __future__ import annotations

import time

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database.models import BotSetting
from utils.helpers import now_utc

# Admin paneldan o'zgartiriladigan sozlamalar: kalit -> (standart qiymat, min, max)
EDITABLE: dict[str, tuple[int, int, int]] = {
    "daily_reward_base": (settings.daily_reward_base, 1, 10_000),
    "daily_reward_step": (settings.daily_reward_step, 0, 1_000),
    "ai_daily_limit": (settings.ai_daily_limit, 0, 1_000),
    "game_daily_coin_limit": (settings.game_daily_coin_limit, 0, 1_000),
    "referral_reward_coins": (settings.referral_reward_coins, 0, 100_000),
    "community_goal": (settings.community_goal, 1, 1_000_000),
}

CACHE_TTL = 30.0
_cache: dict[str, str] = {}
_cache_time: float = 0.0


async def _load(session: AsyncSession) -> dict[str, str]:
    global _cache, _cache_time
    if time.monotonic() - _cache_time < CACHE_TTL:
        return _cache
    rows = (await session.execute(select(BotSetting))).scalars().all()
    _cache = {row.key: row.value for row in rows}
    _cache_time = time.monotonic()
    return _cache


def invalidate_cache() -> None:
    global _cache_time
    _cache_time = 0.0


async def get_raw(session: AsyncSession, key: str, default: str = "") -> str:
    data = await _load(session)
    return data.get(key, default)


async def get_int(session: AsyncSession, key: str) -> int:
    default = EDITABLE[key][0] if key in EDITABLE else 0
    raw = await get_raw(session, key, str(default))
    try:
        return int(raw)
    except ValueError:
        return default


async def set_value(session: AsyncSession, key: str, value: str) -> None:
    row = await session.get(BotSetting, key)
    if row is None:
        session.add(BotSetting(key=key, value=value, updated_at=now_utc()))
    else:
        row.value = value
        row.updated_at = now_utc()
    await session.flush()
    invalidate_cache()


async def is_maintenance(session: AsyncSession) -> bool:
    return (await get_raw(session, "maintenance", "0")) == "1"


async def set_maintenance(session: AsyncSession, enabled: bool) -> None:
    await set_value(session, "maintenance", "1" if enabled else "0")
