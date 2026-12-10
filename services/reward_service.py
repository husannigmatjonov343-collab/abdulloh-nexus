"""Kunlik mukofotlar, kunlik missiyalar va jamoaviy sinov."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from data.catalog import COMMUNITY_REWARD, MISSION_DEFS, MISSIONS_BY_CODE
from database.models import DailyReward, GameSession, UserMission
from database.repositories import get_stats
from services import economy_service, settings_service
from services.economy_service import XpResult
from utils.helpers import local_day_start_utc, today_local, yesterday

MAX_STREAK_BONUS_DAYS = 6  # 7-kundan keyin bonus o'smaydi


@dataclass
class DailyResult:
    ok: bool
    already: bool = False
    coins: int = 0
    xp: XpResult | None = None
    streak: int = 0
    used_freeze: bool = False
    next_coins: int = 0


def calc_daily_coins(base: int, step: int, streak: int) -> int:
    return base + step * min(max(streak - 1, 0), MAX_STREAK_BONUS_DAYS)


async def claim_daily(session: AsyncSession, user_id: int) -> DailyResult:
    today = today_local()
    stats = await get_stats(session, user_id, for_update=True)
    base = await settings_service.get_int(session, "daily_reward_base")
    step = await settings_service.get_int(session, "daily_reward_step")

    if stats.last_daily_date == today:
        return DailyResult(ok=False, already=True, streak=stats.daily_streak,
                           next_coins=calc_daily_coins(base, step, stats.daily_streak + 1))

    used_freeze = False
    last = stats.last_daily_date
    if last == yesterday(today):
        streak = stats.daily_streak + 1
    elif last is not None and last == yesterday(yesterday(today)) and stats.daily_streak > 0:
        # Bir kun o'tkazib yuborilgan — "seriya himoyasi" bo'lsa, seriya saqlanadi
        if await economy_service.consume_item(session, user_id, "streak_freeze"):
            used_freeze = True
            streak = stats.daily_streak + 1
        else:
            streak = 1
    else:
        streak = 1

    coins = calc_daily_coins(base, step, streak)
    xp_amount = settings.daily_reward_xp
    try:
        async with session.begin_nested():
            session.add(DailyReward(user_id=user_id, claimed_on=today, coins=coins, xp=xp_amount, streak=streak))
            await session.flush()
    except IntegrityError:
        return DailyResult(ok=False, already=True, streak=stats.daily_streak)

    stats.last_daily_date = today
    stats.daily_streak = streak
    stats.best_streak = max(stats.best_streak, streak)
    await economy_service.change_balance(session, user_id, coins, "daily", f"Daily reward, streak {streak}")
    xp = await economy_service.add_xp(session, user_id, xp_amount)
    await add_mission_progress(session, user_id, "daily_bonus")
    return DailyResult(ok=True, coins=coins, xp=xp, streak=streak, used_freeze=used_freeze,
                       next_coins=calc_daily_coins(base, step, streak + 1))


# ----------------------------------------------------------------- missions
@dataclass
class MissionView:
    code: str
    target: int
    progress: int
    coins: int
    xp: int
    claimed: bool

    @property
    def done(self) -> bool:
        return self.progress >= self.target


async def _get_mission_row(session: AsyncSession, user_id: int, code: str, day: date) -> UserMission | None:
    await session.flush()
    return (
        await session.execute(
            select(UserMission)
            .where(UserMission.user_id == user_id, UserMission.code == code, UserMission.day == day)
            .execution_options(populate_existing=True)
        )
    ).scalar_one_or_none()


async def _ensure_row(session: AsyncSession, user_id: int, code: str, day: date) -> UserMission:
    row = await _get_mission_row(session, user_id, code, day)
    if row is not None:
        return row
    try:
        async with session.begin_nested():
            row = UserMission(user_id=user_id, code=code, day=day, progress=0, claimed=False)
            session.add(row)
            await session.flush()
        return row
    except IntegrityError:
        row = await _get_mission_row(session, user_id, code, day)
        assert row is not None
        return row


async def _mark_claimed(session: AsyncSession, row_id: int) -> bool:
    """Atomar: faqat bir marta claimed=True bo'lishi mumkin."""
    result = await session.execute(
        update(UserMission)
        .where(UserMission.id == row_id, UserMission.claimed.is_(False))
        .values(claimed=True)
        .returning(UserMission.id)
        .execution_options(synchronize_session=False)
    )
    return result.scalar_one_or_none() is not None


async def add_mission_progress(session: AsyncSession, user_id: int, code: str, amount: int = 1) -> None:
    if code not in MISSIONS_BY_CODE:
        return
    row = await _ensure_row(session, user_id, code, today_local())
    target = MISSIONS_BY_CODE[code]["target"]
    if row.progress < target:
        row.progress = min(target, row.progress + amount)
        await session.flush()


async def list_missions(session: AsyncSession, user_id: int) -> list[MissionView]:
    today = today_local()
    rows = (
        await session.execute(
            select(UserMission).where(UserMission.user_id == user_id, UserMission.day == today)
        )
    ).scalars().all()
    by_code = {r.code: r for r in rows}
    result = []
    for mdef in MISSION_DEFS:
        row = by_code.get(mdef["code"])
        result.append(
            MissionView(
                code=mdef["code"],
                target=mdef["target"],
                progress=row.progress if row else 0,
                coins=mdef["coins"],
                xp=mdef["xp"],
                claimed=row.claimed if row else False,
            )
        )
    return result


async def claim_mission(session: AsyncSession, user_id: int, code: str) -> tuple[str, XpResult | None, int]:
    """('ok'|'not_done'|'claimed'|'unknown', xp, coins)"""
    mdef = MISSIONS_BY_CODE.get(code)
    if mdef is None:
        return "unknown", None, 0
    row = await _get_mission_row(session, user_id, code, today_local())
    if row is None or row.progress < mdef["target"]:
        return "not_done", None, 0
    if row.claimed or not await _mark_claimed(session, row.id):
        return "claimed", None, 0
    xp = await economy_service.grant(session, user_id, mdef["coins"], mdef["xp"], "mission", f"Mission: {code}")
    return "ok", xp, mdef["coins"]


# ----------------------------------------------------------------- community
@dataclass
class CommunityView:
    progress: int
    goal: int
    user_wins_today: int
    claimed: bool
    reward: dict = field(default_factory=lambda: dict(COMMUNITY_REWARD))

    @property
    def reached(self) -> bool:
        return self.progress >= self.goal


async def community_status(session: AsyncSession, user_id: int) -> CommunityView:
    start = local_day_start_utc()
    progress = await session.scalar(
        select(func.count()).select_from(GameSession).where(
            GameSession.status == "won", GameSession.finished_at >= start
        )
    )
    user_wins = await session.scalar(
        select(func.count()).select_from(GameSession).where(
            GameSession.user_id == user_id, GameSession.status == "won", GameSession.finished_at >= start
        )
    )
    row = await _get_mission_row(session, user_id, "community", today_local())
    goal = await settings_service.get_int(session, "community_goal")
    return CommunityView(progress=int(progress or 0), goal=goal, user_wins_today=int(user_wins or 0),
                         claimed=bool(row and row.claimed))


async def claim_community(session: AsyncSession, user_id: int) -> tuple[str, XpResult | None]:
    """('ok'|'not_reached'|'no_contribution'|'claimed', xp)"""
    status = await community_status(session, user_id)
    if status.claimed:
        return "claimed", None
    if not status.reached:
        return "not_reached", None
    if status.user_wins_today < 1:
        return "no_contribution", None
    row = await _ensure_row(session, user_id, "community", today_local())
    if row.claimed or not await _mark_claimed(session, row.id):
        return "claimed", None
    xp = await economy_service.grant(session, user_id, COMMUNITY_REWARD["coins"], COMMUNITY_REWARD["xp"],
                                     "community", "Community challenge")
    return "ok", xp
