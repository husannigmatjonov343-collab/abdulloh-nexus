"""💎 NEXUS ECONOMY va 🎁 DAILY REWARDS"""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy.ext.asyncio import AsyncSession

from data.catalog import COMMUNITY_REWARD, XP_BOOST_MINUTES
from database.models import User
from database.repositories import (
    get_shop_item,
    get_stats,
    get_wallet,
    list_inventory,
    list_shop_items,
    list_transactions,
    refresh_user,
)
from handlers.common import clamp_page, reward_lines, safe_answer, show, total_pages
from keyboards.callbacks import DailyCB, EcoCB, Nav
from keyboards.inline import confirm_kb, daily_menu, economy_menu
from keyboards.main import nav_row, pagination_row
from locales import t
from services import achievement_service, economy_service, reward_service, settings_service
from utils.helpers import fmt_date, fmt_num, progress_bar, strip_tags, today_local, yesterday

router = Router(name="economy")

TX_PER_PAGE = 10


# ------------------------------------------------------------------ economy home
@router.callback_query(Nav.filter(F.to == "economy"))
async def economy_home(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User, lang: str) -> None:
    await state.clear()
    wallet = await get_wallet(session, user.id)
    inventory = await list_inventory(session, user.id)
    text = t(lang, "economy_menu", balance=fmt_num(wallet.balance), earned=fmt_num(wallet.total_earned),
             spent=fmt_num(wallet.total_spent), items=sum(i.quantity for i in inventory))
    await show(callback, text, economy_menu(lang))
    await safe_answer(callback)


# ------------------------------------------------------------------ shop
@router.callback_query(EcoCB.filter(F.action == "shop"))
async def shop(callback: CallbackQuery, session: AsyncSession, user: User, lang: str) -> None:
    items = await list_shop_items(session)
    wallet = await get_wallet(session, user.id)
    kb = InlineKeyboardBuilder()
    for item in items:
        kb.button(text=f"{item.icon} {t(lang, 'item_' + item.code)} — {fmt_num(item.price)}💰",
                  callback_data=EcoCB(action="item", value=item.code))
    kb.adjust(1)
    kb.row(*nav_row(lang, "economy"))
    await show(callback, t(lang, "shop_title", balance=fmt_num(wallet.balance)), kb.as_markup())
    await safe_answer(callback)


@router.callback_query(EcoCB.filter(F.action == "item"))
async def shop_item(callback: CallbackQuery, callback_data: EcoCB, session: AsyncSession, user: User, lang: str) -> None:
    item = await get_shop_item(session, callback_data.value)
    if item is None or not item.is_active:
        await safe_answer(callback, t(lang, "shop_no_item"), alert=True)
        return
    wallet = await get_wallet(session, user.id)
    text = t(lang, "shop_item", icon=item.icon, name=t(lang, "item_" + item.code),
             desc=t(lang, "item_" + item.code + "_desc", minutes=XP_BOOST_MINUTES),
             price=fmt_num(item.price), balance=fmt_num(wallet.balance))
    kb = confirm_kb(lang, EcoCB(action="buy", value=item.code).pack(), EcoCB(action="shop").pack())
    await show(callback, text, kb)
    await safe_answer(callback)


@router.callback_query(EcoCB.filter(F.action == "buy"))
async def shop_buy(callback: CallbackQuery, callback_data: EcoCB, session: AsyncSession, user: User, lang: str) -> None:
    result = await economy_service.purchase(session, user.id, callback_data.value)
    if not result.ok:
        key = {"no_money": "shop_no_money", "owned": "shop_owned"}.get(result.reason, "shop_no_item")
        await safe_answer(callback, t(lang, key, balance=fmt_num(result.balance)), alert=True)
        return
    unlocked = await achievement_service.check_and_award(session, user.id)
    await session.commit()
    item = result.item
    assert item is not None
    text = t(lang, "shop_bought", icon=item.icon, name=t(lang, "item_" + item.code), balance=fmt_num(result.balance))
    if item.kind == "boost":
        text += "\n" + t(lang, "boost_active", until=fmt_date(result.extra["boost_until"]))
    elif item.kind == "badge":
        text += "\n" + t(lang, "badge_hint")
    extra = reward_lines(lang, achievements=unlocked)
    if extra:
        text += "\n\n" + extra
    kb = InlineKeyboardBuilder()
    kb.button(text=t(lang, "btn_inventory"), callback_data=EcoCB(action="inv"))
    kb.button(text=t(lang, "btn_shop"), callback_data=EcoCB(action="shop"))
    kb.adjust(2)
    kb.row(*nav_row(lang, "economy"))
    await show(callback, text, kb.as_markup())
    await safe_answer(callback, "✅")


# ------------------------------------------------------------------ inventory
async def _inventory_view(callback: CallbackQuery, session: AsyncSession, user_id: int, lang: str) -> None:
    user = await refresh_user(session, user_id)
    assert user is not None
    inventory = await list_inventory(session, user_id)
    kb = InlineKeyboardBuilder()
    if not inventory:
        text = t(lang, "inventory_empty")
    else:
        lines = [t(lang, "inventory_title"), ""]
        for inv in inventory:
            item = inv.item
            name = t(lang, "item_" + item.code)
            if item.kind == "badge":
                equipped = user.badge == item.icon
                lines.append(f"{item.icon} {name}" + (" — " + t(lang, "equipped") if equipped else ""))
                if not equipped:
                    kb.row(InlineKeyboardButton(text=t(lang, "btn_equip", icon=item.icon),
                                                callback_data=EcoCB(action="equip", value=item.code).pack()))
            else:
                lines.append(f"{item.icon} {name} × {inv.quantity}")
        text = "\n".join(lines)
        if user.badge:
            kb.row(InlineKeyboardButton(text=t(lang, "btn_unequip"), callback_data=EcoCB(action="unequip").pack()))
    kb.row(InlineKeyboardButton(text=t(lang, "btn_shop"), callback_data=EcoCB(action="shop").pack()))
    kb.row(*nav_row(lang, "economy"))
    await show(callback, text, kb.as_markup())


@router.callback_query(EcoCB.filter(F.action == "inv"))
async def inventory(callback: CallbackQuery, session: AsyncSession, user: User, lang: str) -> None:
    await _inventory_view(callback, session, user.id, lang)
    await safe_answer(callback)


@router.callback_query(EcoCB.filter(F.action == "equip"))
async def equip(callback: CallbackQuery, callback_data: EcoCB, session: AsyncSession, user: User, lang: str) -> None:
    ok = await economy_service.equip_badge(session, user, callback_data.value)
    await session.commit()
    await _inventory_view(callback, session, user.id, lang)
    await safe_answer(callback, t(lang, "badge_equipped") if ok else t(lang, "shop_no_item"), alert=not ok)


@router.callback_query(EcoCB.filter(F.action == "unequip"))
async def unequip(callback: CallbackQuery, session: AsyncSession, user: User, lang: str) -> None:
    await economy_service.equip_badge(session, user, None)
    await session.commit()
    await _inventory_view(callback, session, user.id, lang)
    await safe_answer(callback)


# ------------------------------------------------------------------ transactions
@router.callback_query(EcoCB.filter(F.action == "tx"))
async def transactions(callback: CallbackQuery, callback_data: EcoCB, session: AsyncSession, user: User, lang: str) -> None:
    _, total = await list_transactions(session, user.id, 0, 1)
    pages = total_pages(total, TX_PER_PAGE)
    page = clamp_page(callback_data.page, pages)
    rows, total = await list_transactions(session, user.id, page * TX_PER_PAGE, TX_PER_PAGE)
    if not rows:
        text = t(lang, "tx_empty")
    else:
        lines = [t(lang, "tx_title", total=total), ""]
        for tx in rows:
            sign = "🟢 +" if tx.amount > 0 else "🔴 "
            label = t(lang, "tx_" + tx.type) if f"tx_{tx.type}" in _TX_TYPES else tx.type
            lines.append(f"{sign}{fmt_num(tx.amount)}💰 · {label} · <i>{fmt_date(tx.created_at)}</i>")
        text = "\n".join(lines)
    kb = InlineKeyboardBuilder()
    row = pagination_row(page, pages, lambda p: EcoCB(action="tx", page=p).pack())
    if row:
        kb.row(*row)
    kb.row(*nav_row(lang, "economy"))
    await show(callback, text, kb.as_markup())
    await safe_answer(callback)


_TX_TYPES = {f"tx_{k}" for k in (
    "daily", "game", "purchase", "achievement", "mission", "referral", "referral_welcome",
    "level_up", "community", "admin",
)}


# ------------------------------------------------------------------ missions
async def _missions_view(callback: CallbackQuery, session: AsyncSession, user_id: int, lang: str) -> None:
    missions = await reward_service.list_missions(session, user_id)
    lines = [t(lang, "missions_title"), ""]
    kb = InlineKeyboardBuilder()
    for mv in missions:
        if mv.claimed:
            mark = "✅"
        elif mv.done:
            mark = "🎁"
        else:
            mark = "⏳"
        lines.append(f"{mark} <b>{t(lang, 'mission_' + mv.code, target=mv.target)}</b>")
        lines.append(f"    {progress_bar(mv.progress, mv.target, 8)} {mv.progress}/{mv.target} · +{mv.coins}💰 +{mv.xp} XP")
        if mv.done and not mv.claimed:
            kb.row(InlineKeyboardButton(text=t(lang, "btn_claim_mission", name=t(lang, "mission_" + mv.code, target=mv.target)),
                                        callback_data=EcoCB(action="mclaim", value=mv.code).pack()))
    lines.append("")
    lines.append(t(lang, "missions_reset"))
    kb.row(*nav_row(lang, "economy"))
    await show(callback, "\n".join(lines), kb.as_markup())


@router.callback_query(EcoCB.filter(F.action == "missions"))
async def missions(callback: CallbackQuery, session: AsyncSession, user: User, lang: str) -> None:
    await _missions_view(callback, session, user.id, lang)
    await safe_answer(callback)


@router.callback_query(EcoCB.filter(F.action == "mclaim"))
async def mission_claim(callback: CallbackQuery, callback_data: EcoCB, session: AsyncSession, user: User, lang: str) -> None:
    status, xp, coins = await reward_service.claim_mission(session, user.id, callback_data.value)
    if status != "ok":
        await safe_answer(callback, t(lang, "mission_" + status), alert=True)
        return
    unlocked = await achievement_service.check_and_award(session, user.id)
    await session.commit()
    await _missions_view(callback, session, user.id, lang)
    await safe_answer(callback, strip_tags(reward_lines(lang, xp, coins, unlocked))[:190], alert=True)


# ------------------------------------------------------------------ community challenge
@router.callback_query(EcoCB.filter(F.action == "comm"))
async def community(callback: CallbackQuery, session: AsyncSession, user: User, lang: str) -> None:
    status = await reward_service.community_status(session, user.id)
    text = t(lang, "community_view", progress=fmt_num(status.progress), goal=fmt_num(status.goal),
             bar=progress_bar(status.progress, status.goal, 12), mine=status.user_wins_today,
             coins=COMMUNITY_REWARD["coins"], xp=COMMUNITY_REWARD["xp"])
    if status.claimed:
        text += "\n\n" + t(lang, "community_claimed")
    kb = InlineKeyboardBuilder()
    if status.reached and not status.claimed:
        kb.row(InlineKeyboardButton(text=t(lang, "btn_claim"), callback_data=EcoCB(action="cclaim").pack()))
    kb.row(InlineKeyboardButton(text=t(lang, "btn_games"), callback_data=Nav(to="games").pack()))
    kb.row(*nav_row(lang, "economy"))
    await show(callback, text, kb.as_markup())
    await safe_answer(callback)


@router.callback_query(EcoCB.filter(F.action == "cclaim"))
async def community_claim(callback: CallbackQuery, session: AsyncSession, user: User, lang: str) -> None:
    status, xp = await reward_service.claim_community(session, user.id)
    if status != "ok":
        await safe_answer(callback, t(lang, "community_" + status), alert=True)
        return
    await session.commit()
    await safe_answer(callback, t(lang, "community_ok", coins=COMMUNITY_REWARD["coins"], xp=xp.gained if xp else 0), alert=True)
    await community(callback, session, user, lang)  # ichidagi qayta answer() jim o'tadi


# ------------------------------------------------------------------ daily rewards
async def _daily_text(session: AsyncSession, user_id: int, lang: str) -> tuple[str, bool]:
    stats = await get_stats(session, user_id)
    base = await settings_service.get_int(session, "daily_reward_base")
    step = await settings_service.get_int(session, "daily_reward_step")
    can_claim = stats.last_daily_date != today_local()
    if can_claim:
        next_streak = stats.daily_streak + 1 if stats.last_daily_date == yesterday(today_local()) else 1
        status = t(lang, "daily_available", coins=reward_service.calc_daily_coins(base, step, next_streak))
    else:
        status = t(lang, "daily_claimed_today",
                   coins=reward_service.calc_daily_coins(base, step, stats.daily_streak + 1))
    text = t(lang, "daily_view", streak=stats.daily_streak, best=stats.best_streak, status=status,
             max_bonus=reward_service.calc_daily_coins(base, step, 7))
    return text, can_claim


@router.callback_query(Nav.filter(F.to == "daily"))
async def daily_home(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User, lang: str) -> None:
    await state.clear()
    text, can_claim = await _daily_text(session, user.id, lang)
    await show(callback, text, daily_menu(lang, can_claim))
    await safe_answer(callback)


@router.message(Command("daily"))
async def cmd_daily(message: Message, state: FSMContext, session: AsyncSession, user: User, lang: str) -> None:
    await state.clear()
    text, can_claim = await _daily_text(session, user.id, lang)
    await message.answer(text, reply_markup=daily_menu(lang, can_claim))


@router.callback_query(DailyCB.filter(F.action == "claim"))
async def daily_claim(callback: CallbackQuery, session: AsyncSession, user: User, lang: str) -> None:
    result = await reward_service.claim_daily(session, user.id)
    if not result.ok:
        await safe_answer(callback, t(lang, "daily_already"), alert=True)
        return
    unlocked = await achievement_service.check_and_award(session, user.id)
    await session.commit()
    text = t(lang, "daily_success", streak=result.streak)
    if result.used_freeze:
        text += "\n" + t(lang, "daily_freeze_used")
    text += "\n\n" + reward_lines(lang, result.xp, result.coins, unlocked)
    text += "\n\n" + t(lang, "daily_next", coins=result.next_coins)
    await show(callback, text, daily_menu(lang, False))
    await safe_answer(callback, "🎁")
