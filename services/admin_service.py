"""Admin panel uchun statistika, foydalanuvchilarni boshqarish va xabar tarqatish."""
from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter
from sqlalchemy import func, select, text, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from config import settings
from database import models as m
from database.models import AdminLog, ErrorLog, GameSession, Transaction, User, UserStats, Wallet
from database.repositories import since
from utils.helpers import local_day_start_utc

logger = logging.getLogger(__name__)


def is_admin(user_id: int | None) -> bool:
    return user_id is not None and user_id in settings.admin_ids


async def log_action(session: AsyncSession, admin_id: int, action: str, details: str = "") -> None:
    session.add(AdminLog(admin_id=admin_id, action=action[:64], details=details[:2000]))
    await session.flush()


async def save_error(session_maker: async_sessionmaker[AsyncSession], user_id: int | None,
                     error_type: str, message: str) -> None:
    try:
        async with session_maker() as session:
            session.add(ErrorLog(user_id=user_id, error_type=error_type[:128], message=message[:3000]))
            await session.commit()
    except Exception:  # xato logini yozishdagi xato botni to'xtatmasligi kerak
        logger.exception("Xatoni bazaga yozib bo'lmadi")


@dataclass
class BotStats:
    total_users: int
    active_today: int
    active_week: int
    new_today: int
    banned: int
    blocked: int
    games_today: int
    games_total: int
    ai_total: int
    coins_in_circulation: int
    tx_today: int


async def collect_stats(session: AsyncSession) -> BotStats:
    day_start = local_day_start_utc()

    async def count(stmt) -> int:
        return int(await session.scalar(stmt) or 0)

    return BotStats(
        total_users=await count(select(func.count()).select_from(User)),
        active_today=await count(select(func.count()).select_from(User).where(User.last_active_at >= day_start)),
        active_week=await count(select(func.count()).select_from(User).where(User.last_active_at >= since(24 * 7))),
        new_today=await count(select(func.count()).select_from(User).where(User.created_at >= day_start)),
        banned=await count(select(func.count()).select_from(User).where(User.is_banned.is_(True))),
        blocked=await count(select(func.count()).select_from(User).where(User.is_blocked.is_(True))),
        games_today=await count(select(func.count()).select_from(GameSession).where(GameSession.started_at >= day_start)),
        games_total=await count(select(func.count()).select_from(GameSession)),
        ai_total=await count(select(func.coalesce(func.sum(UserStats.ai_requests), 0))),
        coins_in_circulation=await count(select(func.coalesce(func.sum(Wallet.balance), 0))),
        tx_today=await count(select(func.count()).select_from(Transaction).where(Transaction.created_at >= day_start)),
    )


async def database_stats(session: AsyncSession) -> tuple[list[tuple[str, int]], str]:
    rows: list[tuple[str, int]] = []
    for table in m.Base.metadata.sorted_tables:
        cnt = await session.scalar(select(func.count()).select_from(table))
        rows.append((table.name, int(cnt or 0)))
    size = "—"
    if not settings.is_sqlite:
        try:
            size = str(await session.scalar(text("SELECT pg_size_pretty(pg_database_size(current_database()))")))
        except Exception:
            size = "—"
    return rows, size


async def list_users(session: AsyncSession, offset: int, limit: int) -> tuple[list[User], int]:
    total = int(await session.scalar(select(func.count()).select_from(User)) or 0)
    rows = (
        await session.execute(select(User).order_by(User.created_at.desc()).offset(offset).limit(limit))
    ).scalars().all()
    return list(rows), total


async def set_ban(session: AsyncSession, user_id: int, banned: bool) -> bool:
    result = await session.execute(
        update(User).where(User.id == user_id).values(is_banned=banned).returning(User.id)
        .execution_options(synchronize_session=False)
    )
    found = result.scalar_one_or_none() is not None
    obj = await session.get(User, user_id)
    if obj is not None:
        await session.refresh(obj)
    return found


async def list_errors(session: AsyncSession, offset: int, limit: int) -> tuple[list[ErrorLog], int]:
    total = int(await session.scalar(select(func.count()).select_from(ErrorLog)) or 0)
    rows = (
        await session.execute(select(ErrorLog).order_by(ErrorLog.id.desc()).offset(offset).limit(limit))
    ).scalars().all()
    return list(rows), total


async def list_admin_logs(session: AsyncSession, offset: int, limit: int) -> tuple[list[AdminLog], int]:
    total = int(await session.scalar(select(func.count()).select_from(AdminLog)) or 0)
    rows = (
        await session.execute(select(AdminLog).order_by(AdminLog.id.desc()).offset(offset).limit(limit))
    ).scalars().all()
    return list(rows), total


# ------------------------------------------------------------------ broadcast
@dataclass
class BroadcastReport:
    total: int = 0
    sent: int = 0
    failed: int = 0
    blocked: int = 0
    last_id: int = 0        # oxirgi ishlangan foydalanuvchi ID si (davom ettirish uchun)
    finished: bool = True   # serverless'da vaqt tugasa False bo'ladi


async def broadcast(
    bot: Bot,
    session_maker: async_sessionmaker[AsyncSession],
    from_chat_id: int,
    message_id: int,
    batch_size: int = 500,
    start_after: int = 0,
    deadline: float | None = None,
) -> BroadcastReport:
    """Xabarni barcha faol foydalanuvchilarga nusxalaydi (Telegram limitlariga rioya qilib).

    deadline (time.monotonic() qiymati) berilsa — vaqt tugaganda to'xtaydi va
    report.finished=False, report.last_id bilan qaytadi; keyin start_after=last_id bilan davom ettiriladi.
    """
    report = BroadcastReport(last_id=start_after)
    delay = 1 / max(1, settings.broadcast_rate)
    last_id = start_after
    while True:
        async with session_maker() as session:
            ids = (
                await session.execute(
                    select(User.id)
                    .where(User.id > last_id, User.is_banned.is_(False), User.is_blocked.is_(False))
                    .order_by(User.id)
                    .limit(batch_size)
                )
            ).scalars().all()
        if not ids:
            break
        blocked_ids: list[int] = []
        stopped = False
        for uid in ids:
            if deadline is not None and time.monotonic() > deadline:
                stopped = True
                break
            report.total += 1
            for _attempt in range(3):
                try:
                    await bot.copy_message(chat_id=uid, from_chat_id=from_chat_id, message_id=message_id)
                    report.sent += 1
                    break
                except TelegramRetryAfter as exc:
                    await asyncio.sleep(exc.retry_after + 1)
                except TelegramForbiddenError:
                    report.blocked += 1
                    blocked_ids.append(uid)
                    break
                except TelegramBadRequest:
                    report.failed += 1
                    break
                except Exception:
                    await asyncio.sleep(1)
            else:
                report.failed += 1
            last_id = uid
            await asyncio.sleep(delay)
        if blocked_ids:
            async with session_maker() as session:
                await session.execute(update(User).where(User.id.in_(blocked_ids)).values(is_blocked=True))
                await session.commit()
        report.last_id = last_id
        if stopped:
            report.finished = False
            return report
    report.last_id = last_id
    return report
