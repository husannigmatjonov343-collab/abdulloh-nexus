"""Virtual iqtisod: tangalar, XP, do'kon.

Tangalarning real pul qiymati YO'Q — ular faqat bot ichidagi o'yin valyutasi.
Balans o'zgarishlari atomar UPDATE ... RETURNING orqali bajariladi,
shuning uchun parallel so'rovlarda ham balans manfiy bo'lib qolmaydi.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import timedelta

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.attributes import set_committed_value

from data.catalog import XP_BOOST_MINUTES
from database.models import InventoryItem, ShopItem, Transaction, User, Wallet
from database.repositories import get_inventory_item, get_stats, get_shop_item
from services.levels import level_from_xp, level_up_bonus
from utils.helpers import as_aware, now_utc


class InsufficientFunds(Exception):
    pass


@dataclass
class XpResult:
    gained: int
    total: int
    level: int
    leveled_up: bool = False
    level_bonus: int = 0
    boosted: bool = False


@dataclass
class PurchaseResult:
    ok: bool
    reason: str = ""            # no_item | no_money | owned
    balance: int = 0
    item: ShopItem | None = None
    extra: dict = field(default_factory=dict)


async def change_balance(
    session: AsyncSession,
    user_id: int,
    amount: int,
    tx_type: str,
    description: str = "",
) -> int:
    """Balansni atomar o'zgartiradi. Yetarli mablag' bo'lmasa InsufficientFunds."""
    if amount == 0:
        wallet = await session.get(Wallet, user_id)
        return wallet.balance if wallet else 0
    values = {"balance": Wallet.balance + amount}
    if amount > 0:
        values["total_earned"] = Wallet.total_earned + amount
    else:
        values["total_spent"] = Wallet.total_spent + (-amount)
    stmt = (
        update(Wallet)
        .where(Wallet.user_id == user_id, Wallet.balance + amount >= 0)
        .values(**values)
        .returning(Wallet.balance)
        .execution_options(synchronize_session=False)
    )
    new_balance = (await session.execute(stmt)).scalar_one_or_none()
    if new_balance is None:
        raise InsufficientFunds()
    session.add(
        Transaction(
            user_id=user_id,
            amount=amount,
            balance_after=new_balance,
            type=tx_type,
            description=description[:255],
        )
    )
    await session.flush()
    return int(new_balance)


async def add_xp(session: AsyncSession, user_id: int, amount: int, use_boost: bool = True) -> XpResult:
    """XP qo'shadi, darajani yangilaydi, darajaga chiqish bonusini beradi."""
    stats = await get_stats(session, user_id)
    boosted = False
    if use_boost and amount > 0:
        boost_until = as_aware(stats.xp_boost_until)
        if boost_until and boost_until > now_utc():
            amount *= 2
            boosted = True
    if amount <= 0:
        user = await session.get(User, user_id)
        return XpResult(gained=0, total=user.xp if user else 0, level=user.level if user else 1)

    stmt = (
        update(User)
        .where(User.id == user_id)
        .values(xp=User.xp + amount)
        .returning(User.xp, User.level)
        .execution_options(synchronize_session=False)
    )
    row = (await session.execute(stmt)).one()
    new_xp, old_level = int(row[0]), int(row[1])
    new_level = level_from_xp(new_xp)

    stats.daily_xp += amount

    user_obj = await session.get(User, user_id)
    if user_obj is not None:
        set_committed_value(user_obj, "xp", new_xp)

    result = XpResult(gained=amount, total=new_xp, level=max(new_level, old_level), boosted=boosted)
    if new_level > old_level:
        await session.execute(
            update(User)
            .where(User.id == user_id, User.level < new_level)
            .values(level=new_level)
            .execution_options(synchronize_session=False)
        )
        if user_obj is not None:
            set_committed_value(user_obj, "level", new_level)
        bonus = sum(level_up_bonus(lvl) for lvl in range(old_level + 1, new_level + 1))
        await change_balance(session, user_id, bonus, "level_up", f"Level {new_level}")
        result.leveled_up = True
        result.level_bonus = bonus
    await session.flush()
    return result


async def grant(session: AsyncSession, user_id: int, coins: int, xp: int, tx_type: str, description: str = "") -> XpResult:
    """Tanga va XP ni birga berish."""
    if coins:
        await change_balance(session, user_id, coins, tx_type, description)
    return await add_xp(session, user_id, xp)


async def purchase(session: AsyncSession, user_id: int, item_code: str) -> PurchaseResult:
    item = await get_shop_item(session, item_code)
    if item is None or not item.is_active:
        return PurchaseResult(ok=False, reason="no_item")

    inv = await get_inventory_item(session, user_id, item_code)
    if item.kind == "badge" and inv is not None and inv.quantity > 0:
        return PurchaseResult(ok=False, reason="owned", item=item)

    try:
        async with session.begin_nested():
            balance = await change_balance(session, user_id, -item.price, "purchase", f"Shop: {item.code}")
            extra: dict = {}
            if item.kind == "boost":
                stats = await get_stats(session, user_id)
                start = as_aware(stats.xp_boost_until)
                base = start if start and start > now_utc() else now_utc()
                stats.xp_boost_until = base + timedelta(minutes=XP_BOOST_MINUTES)
                extra["boost_until"] = stats.xp_boost_until
            else:
                if inv is None:
                    session.add(InventoryItem(user_id=user_id, item_id=item.id, quantity=1))
                else:
                    inv.quantity += 1
            await session.flush()
    except InsufficientFunds:
        wallet = await session.get(Wallet, user_id)
        return PurchaseResult(ok=False, reason="no_money", item=item, balance=wallet.balance if wallet else 0)
    return PurchaseResult(ok=True, item=item, balance=balance, extra=extra)


async def equip_badge(session: AsyncSession, user: User, item_code: str | None) -> bool:
    """Profil nishonini tanlash (None — olib tashlash)."""
    if item_code is None:
        user.badge = None
        await session.flush()
        return True
    inv = await get_inventory_item(session, user.id, item_code)
    if inv is None or inv.quantity <= 0 or inv.item.kind != "badge":
        return False
    user.badge = inv.item.icon
    await session.flush()
    return True


async def consume_item(session: AsyncSession, user_id: int, item_code: str) -> bool:
    inv = await get_inventory_item(session, user_id, item_code)
    if inv is None or inv.quantity <= 0:
        return False
    inv.quantity -= 1
    await session.flush()
    return True
