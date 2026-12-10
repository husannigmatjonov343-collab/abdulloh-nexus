"""Yutuqlar: shartlarni tekshirish va mukofot berish."""
from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Achievement, Referral, Transaction, User, UserAchievement
from database.repositories import get_stats, get_wallet, list_user_achievements
from services import economy_service


@dataclass
class Unlocked:
    code: str
    icon: str
    xp: int
    coins: int


async def check_and_award(session: AsyncSession, user_id: int) -> list[Unlocked]:
    """Yangi ochilgan yutuqlarni bazaga yozadi va mukofotlarni beradi."""
    owned = await list_user_achievements(session, user_id)
    all_achievements = {a.code: a for a in (await session.execute(select(Achievement))).scalars().all()}
    candidates = [code for code in all_achievements if code not in owned]
    if not candidates:
        return []

    stats = await get_stats(session, user_id)
    wallet = await get_wallet(session, user_id)
    user = await session.get(User, user_id)
    if user is None:
        return []

    referrals = None
    purchases = None

    async def ref_count() -> int:
        nonlocal referrals
        if referrals is None:
            referrals = int(
                await session.scalar(
                    select(func.count()).select_from(Referral).where(
                        Referral.referrer_id == user_id, Referral.rewarded.is_(True)
                    )
                )
                or 0
            )
        return referrals

    async def purchase_count() -> int:
        nonlocal purchases
        if purchases is None:
            purchases = int(
                await session.scalar(
                    select(func.count()).select_from(Transaction).where(
                        Transaction.user_id == user_id, Transaction.type == "purchase"
                    )
                )
                or 0
            )
        return purchases

    async def met(code: str) -> bool:
        match code:
            case "first_game":
                return stats.games_played >= 1
            case "games_25":
                return stats.games_played >= 25
            case "games_100":
                return stats.games_played >= 100
            case "quiz_master":
                return stats.quiz_correct >= 25
            case "ai_explorer":
                return stats.ai_requests >= 10
            case "streak_7":
                return stats.best_streak >= 7
            case "streak_30":
                return stats.best_streak >= 30
            case "level_5":
                return user.level >= 5
            case "level_10":
                return user.level >= 10
            case "rich":
                return wallet.total_earned >= 5000
            case "referral_3":
                return await ref_count() >= 3
            case "tool_master":
                return stats.tools_used >= 25
            case "shopper":
                return await purchase_count() >= 1
        return False

    unlocked: list[Unlocked] = []
    for code in candidates:
        if not await met(code):
            continue
        ach = all_achievements[code]
        try:
            async with session.begin_nested():
                session.add(UserAchievement(user_id=user_id, achievement_id=ach.id))
                await session.flush()
        except IntegrityError:  # parallel so'rov allaqachon yozgan
            continue
        unlocked.append(Unlocked(code=code, icon=ach.icon, xp=ach.xp_reward, coins=ach.coin_reward))

    for item in unlocked:
        await economy_service.grant(session, user_id, item.coins, item.xp, "achievement", f"Achievement: {item.code}")
    return unlocked
