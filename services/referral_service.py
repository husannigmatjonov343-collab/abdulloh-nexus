"""Referal tizimi va suiiste'mollikdan himoya.

Himoya qoidalari:
  * faqat YANGI ro'yxatdan o'tayotgan foydalanuvchi referal bo'la oladi;
  * o'zini o'zi taklif qilish taqiqlangan (DB CHECK constraint ham bor);
  * har bir foydalanuvchi faqat bir marta taklif qilinishi mumkin (UNIQUE);
  * taklif qiluvchi bloklangan bo'lmasligi va mavjud bo'lishi kerak;
  * bir kunda bitta taklif qiluvchi uchun limit (REFERRAL_DAILY_LIMIT);
  * mukofot darhol emas, taklif qilingan foydalanuvchi FAOL bo'lgach beriladi
    (kamida bitta o'yinni yakunlashi kerak) — soxta akkauntlarni kamaytiradi.
"""
from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database.models import Referral, User
from database.repositories import get_stats, since
from services import economy_service, settings_service
from utils.helpers import now_utc

ACTIVATION_MIN_GAMES = 1


@dataclass
class ActivationResult:
    referrer_id: int
    coins: int
    welcome_coins: int


async def register_referral(session: AsyncSession, new_user_id: int, referrer_id: int) -> bool:
    if referrer_id == new_user_id:
        return False
    referrer = await session.get(User, referrer_id)
    if referrer is None or referrer.is_banned:
        return False
    today_count = await session.scalar(
        select(func.count()).select_from(Referral).where(
            Referral.referrer_id == referrer_id, Referral.created_at >= since(24)
        )
    )
    if int(today_count or 0) >= settings.referral_daily_limit:
        return False
    try:
        async with session.begin_nested():
            session.add(Referral(referrer_id=referrer_id, referred_id=new_user_id))
            await session.flush()
    except IntegrityError:
        return False
    return True


async def try_activate(session: AsyncSession, user_id: int) -> ActivationResult | None:
    """Taklif qilingan foydalanuvchi faol bo'lsa — ikkala tomonga mukofot."""
    referral = (
        await session.execute(
            select(Referral).where(Referral.referred_id == user_id, Referral.rewarded.is_(False))
        )
    ).scalar_one_or_none()
    if referral is None:
        return None
    stats = await get_stats(session, user_id)
    if stats.games_played < ACTIVATION_MIN_GAMES:
        return None
    referrer = await session.get(User, referral.referrer_id)
    # Atomar belgilash: mukofot faqat bir marta
    marked = await session.execute(
        update(Referral)
        .where(Referral.id == referral.id, Referral.rewarded.is_(False))
        .values(rewarded=True, activated_at=now_utc())
        .returning(Referral.id)
        .execution_options(synchronize_session=False)
    )
    if marked.scalar_one_or_none() is None:
        return None
    coins = await settings_service.get_int(session, "referral_reward_coins")
    welcome = settings.referral_welcome_coins
    if referrer is not None and not referrer.is_banned:
        await economy_service.grant(session, referrer.id, coins, settings.referral_reward_xp,
                                    "referral", f"Referral: {user_id}")
    else:
        coins = 0
    await economy_service.change_balance(session, user_id, welcome, "referral_welcome", "Welcome bonus")
    return ActivationResult(referrer_id=referral.referrer_id, coins=coins, welcome_coins=welcome)
