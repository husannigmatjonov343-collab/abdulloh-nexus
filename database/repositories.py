"""Ma'lumotlar bazasi bilan ishlash uchun repository funksiyalari.

Barcha so'rovlar SQLAlchemy ORM / Core orqali parametrlangan holda
bajariladi — SQL injection imkoniyati yo'q.
"""
from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from data.catalog import ACHIEVEMENT_DEFS, GAME_DEFS, SHOP_DEFS
from database.models import (
    Achievement,
    Game,
    InventoryItem,
    Referral,
    ShopItem,
    Transaction,
    User,
    UserAchievement,
    UserStats,
    Wallet,
)
from utils.helpers import as_aware, now_utc, today_local

LAST_ACTIVE_UPDATE_INTERVAL = timedelta(seconds=60)


# ------------------------------------------------------------------ users
async def get_user(session: AsyncSession, user_id: int) -> User | None:
    return await session.get(User, user_id)


async def get_or_create_user(
    session: AsyncSession,
    user_id: int,
    username: str | None,
    first_name: str | None,
    language: str,
) -> tuple[User, bool]:
    """Foydalanuvchini topadi yoki yaratadi. (user, yangi_yaratildimi)"""
    user = await session.get(User, user_id)
    if user is not None:
        changed = False
        if user.username != username:
            user.username = username
            changed = True
        if first_name and user.first_name != first_name[:128]:
            user.first_name = first_name[:128]
            changed = True
        now = now_utc()
        last = as_aware(user.last_active_at)
        if last is None or now - last > LAST_ACTIVE_UPDATE_INTERVAL:
            user.last_active_at = now
            changed = True
        if user.is_blocked:
            user.is_blocked = False
            changed = True
        if changed:
            await session.flush()
        return user, False

    try:
        async with session.begin_nested():
            user = User(
                id=user_id,
                username=username,
                first_name=(first_name or "")[:128],
                language=language,
            )
            session.add(user)
            session.add(UserStats(user_id=user_id))
            session.add(Wallet(user_id=user_id))
            await session.flush()
        return user, True
    except IntegrityError:
        # Parallel so'rov foydalanuvchini allaqachon yaratgan
        user = await session.get(User, user_id, populate_existing=True)
        if user is None:  # pragma: no cover
            raise
        return user, False


async def get_stats(session: AsyncSession, user_id: int, for_update: bool = False) -> UserStats:
    await session.flush()  # kutilayotgan o'zgarishlar populate_existing bilan yo'qolmasligi uchun
    stmt = select(UserStats).where(UserStats.user_id == user_id).execution_options(populate_existing=True)
    if for_update:
        stmt = stmt.with_for_update()
    stats = (await session.execute(stmt)).scalar_one_or_none()
    if stats is None:
        stats = UserStats(user_id=user_id)
        session.add(stats)
        await session.flush()
    reset_daily_counters(stats)
    return stats


def reset_daily_counters(stats: UserStats) -> None:
    today = today_local()
    if stats.stats_date != today:
        stats.stats_date = today
        stats.daily_xp = 0
        stats.games_today = 0
        stats.ai_today = 0


async def get_wallet(session: AsyncSession, user_id: int) -> Wallet:
    await session.flush()
    stmt = select(Wallet).where(Wallet.user_id == user_id).execution_options(populate_existing=True)
    wallet = (await session.execute(stmt)).scalar_one_or_none()
    if wallet is None:
        wallet = Wallet(user_id=user_id)
        session.add(wallet)
        await session.flush()
    return wallet


async def refresh_user(session: AsyncSession, user_id: int) -> User | None:
    await session.flush()
    stmt = select(User).where(User.id == user_id).execution_options(populate_existing=True)
    return (await session.execute(stmt)).scalar_one_or_none()


# ------------------------------------------------------------------ rankings
async def user_rank_by_xp(session: AsyncSession, user: User) -> int:
    stmt = select(func.count()).select_from(User).where(User.xp > user.xp, User.is_banned.is_(False))
    return int((await session.execute(stmt)).scalar_one()) + 1


async def user_achievement_count(session: AsyncSession, user_id: int) -> int:
    stmt = select(func.count()).select_from(UserAchievement).where(UserAchievement.user_id == user_id)
    return int((await session.execute(stmt)).scalar_one())


async def referral_counts(session: AsyncSession, user_id: int) -> tuple[int, int]:
    """(jami taklif qilinganlar, faollashganlar)"""
    total = await session.scalar(select(func.count()).select_from(Referral).where(Referral.referrer_id == user_id))
    active = await session.scalar(
        select(func.count()).select_from(Referral).where(Referral.referrer_id == user_id, Referral.rewarded.is_(True))
    )
    return int(total or 0), int(active or 0)


async def list_transactions(session: AsyncSession, user_id: int, offset: int, limit: int) -> tuple[list[Transaction], int]:
    total = await session.scalar(select(func.count()).select_from(Transaction).where(Transaction.user_id == user_id))
    rows = (
        await session.execute(
            select(Transaction)
            .where(Transaction.user_id == user_id)
            .order_by(Transaction.created_at.desc(), Transaction.id.desc())
            .offset(offset)
            .limit(limit)
        )
    ).scalars().all()
    return list(rows), int(total or 0)


async def list_user_achievements(session: AsyncSession, user_id: int) -> set[str]:
    rows = await session.execute(
        select(Achievement.code)
        .join(UserAchievement, UserAchievement.achievement_id == Achievement.id)
        .where(UserAchievement.user_id == user_id)
    )
    return set(rows.scalars().all())


async def list_inventory(session: AsyncSession, user_id: int) -> list[InventoryItem]:
    rows = await session.execute(
        select(InventoryItem)
        .where(InventoryItem.user_id == user_id, InventoryItem.quantity > 0)
        .order_by(InventoryItem.acquired_at)
    )
    return list(rows.scalars().unique().all())


async def get_inventory_item(session: AsyncSession, user_id: int, item_code: str) -> InventoryItem | None:
    await session.flush()
    row = await session.execute(
        select(InventoryItem)
        .join(ShopItem, ShopItem.id == InventoryItem.item_id)
        .where(InventoryItem.user_id == user_id, ShopItem.code == item_code)
        .execution_options(populate_existing=True)
    )
    return row.scalars().unique().one_or_none()


async def list_shop_items(session: AsyncSession) -> list[ShopItem]:
    rows = await session.execute(select(ShopItem).where(ShopItem.is_active.is_(True)).order_by(ShopItem.price))
    return list(rows.scalars().all())


async def get_shop_item(session: AsyncSession, code: str) -> ShopItem | None:
    return (await session.execute(select(ShopItem).where(ShopItem.code == code))).scalar_one_or_none()


async def get_game(session: AsyncSession, code: str) -> Game | None:
    return (await session.execute(select(Game).where(Game.code == code))).scalar_one_or_none()


# ------------------------------------------------------------------ seed
async def seed_reference_data(session: AsyncSession) -> None:
    """O'yinlar, yutuqlar va do'kon mahsulotlarini sinxronlash (idempotent)."""
    existing_games = {g.code: g for g in (await session.execute(select(Game))).scalars().all()}
    for gdef in GAME_DEFS:
        game = existing_games.get(gdef["code"])
        if game is None:
            session.add(Game(code=gdef["code"], xp_reward=gdef["xp"], coin_reward=gdef["coins"], time_limit=gdef["time_limit"]))
        else:
            game.xp_reward, game.coin_reward, game.time_limit = gdef["xp"], gdef["coins"], gdef["time_limit"]

    existing_ach = {a.code: a for a in (await session.execute(select(Achievement))).scalars().all()}
    for adef in ACHIEVEMENT_DEFS:
        ach = existing_ach.get(adef["code"])
        if ach is None:
            session.add(Achievement(code=adef["code"], icon=adef["icon"], xp_reward=adef["xp"], coin_reward=adef["coins"]))
        else:
            ach.icon, ach.xp_reward, ach.coin_reward = adef["icon"], adef["xp"], adef["coins"]

    existing_items = {i.code: i for i in (await session.execute(select(ShopItem))).scalars().all()}
    for sdef in SHOP_DEFS:
        item = existing_items.get(sdef["code"])
        if item is None:
            session.add(ShopItem(code=sdef["code"], icon=sdef["icon"], kind=sdef["kind"], price=sdef["price"]))
        else:
            item.icon, item.kind, item.price = sdef["icon"], sdef["kind"], sdef["price"]

    await session.commit()


def since(hours: int = 24) -> datetime:
    return now_utc() - timedelta(hours=hours)
