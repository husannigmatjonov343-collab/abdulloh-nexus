"""👤 MY PROFILE"""
from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from data.catalog import ACHIEVEMENT_DEFS
from database.models import User
from database.repositories import (
    get_stats,
    get_wallet,
    list_user_achievements,
    referral_counts,
    refresh_user,
    user_achievement_count,
    user_rank_by_xp,
)
from handlers.common import clamp_page, safe_answer, show, total_pages
from keyboards.callbacks import Nav, ProfCB
from keyboards.inline import profile_menu
from keyboards.main import nav_row, pagination_row
from locales import LANGUAGE_LABELS, t
from services import settings_service
from services.levels import level_progress, level_title
from utils.helpers import as_aware, esc, fmt_date, fmt_num, now_utc, progress_bar

router = Router(name="profile")

ACH_PER_PAGE = 7


async def profile_text(session: AsyncSession, user_id: int, lang: str) -> str:
    user = await refresh_user(session, user_id)
    assert user is not None
    stats = await get_stats(session, user_id)
    wallet = await get_wallet(session, user_id)
    level, cur, need = level_progress(user.xp)
    rank = await user_rank_by_xp(session, user)
    ach_count = await user_achievement_count(session, user_id)
    boost_until = as_aware(stats.xp_boost_until)
    boost = ""
    if boost_until and boost_until > now_utc():
        boost = "\n" + t(lang, "profile_boost", until=fmt_date(boost_until))
    return t(
        lang,
        "profile",
        badge=user.badge or "🛸",
        name=esc(user.first_name or "—"),
        username=("@" + esc(user.username)) if user.username else "—",
        uid=user.id,
        reg=fmt_date(user.created_at),
        level=level,
        title=level_title(level),
        bar=progress_bar(cur, need),
        cur=fmt_num(cur),
        need=fmt_num(need),
        xp=fmt_num(user.xp),
        coins=fmt_num(wallet.balance),
        rank=rank,
        ach=ach_count,
        ach_total=len(ACHIEVEMENT_DEFS),
        streak=stats.daily_streak,
        language=LANGUAGE_LABELS.get(user.language, user.language),
    ) + boost


@router.callback_query(Nav.filter(F.to == "profile"))
async def profile_home(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User, lang: str) -> None:
    await state.clear()
    await show(callback, await profile_text(session, user.id, lang), profile_menu(lang))
    await safe_answer(callback)


@router.message(Command("profile"))
async def cmd_profile(message: Message, state: FSMContext, session: AsyncSession, user: User, lang: str) -> None:
    await state.clear()
    await message.answer(await profile_text(session, user.id, lang), reply_markup=profile_menu(lang))


@router.callback_query(ProfCB.filter(F.action == "ach"))
async def achievements(callback: CallbackQuery, callback_data: ProfCB, session: AsyncSession,
                       user: User, lang: str) -> None:
    owned = await list_user_achievements(session, user.id)
    pages = total_pages(len(ACHIEVEMENT_DEFS), ACH_PER_PAGE)
    page = clamp_page(callback_data.page, pages)
    chunk = ACHIEVEMENT_DEFS[page * ACH_PER_PAGE:(page + 1) * ACH_PER_PAGE]
    lines = [t(lang, "achievements_title", have=len(owned), total=len(ACHIEVEMENT_DEFS)), ""]
    for adef in chunk:
        done = adef["code"] in owned
        mark = "✅" if done else "🔒"
        reward = []
        if adef["coins"]:
            reward.append(f"{adef['coins']}💰")
        if adef["xp"]:
            reward.append(f"{adef['xp']} XP")
        lines.append(f"{mark} {adef['icon']} <b>{t(lang, 'ach_' + adef['code'])}</b> — {' + '.join(reward)}")
        lines.append(f"    <i>{t(lang, 'ach_' + adef['code'] + '_desc')}</i>")
    kb = InlineKeyboardBuilder()
    row = pagination_row(page, pages, lambda p: ProfCB(action="ach", page=p).pack())
    if row:
        kb.row(*row)
    kb.row(*nav_row(lang, "profile"))
    await show(callback, "\n".join(lines), kb.as_markup())
    await safe_answer(callback)


@router.callback_query(ProfCB.filter(F.action == "stats"))
async def stats_view(callback: CallbackQuery, session: AsyncSession, user: User, lang: str) -> None:
    stats = await get_stats(session, user.id)
    wallet = await get_wallet(session, user.id)
    winrate = round(100 * stats.games_won / stats.games_played) if stats.games_played else 0
    text = t(
        lang, "stats_view",
        played=stats.games_played, won=stats.games_won, winrate=winrate, quiz=stats.quiz_correct,
        ai=stats.ai_requests, tools=stats.tools_used, streak=stats.daily_streak, best=stats.best_streak,
        earned=fmt_num(wallet.total_earned), spent=fmt_num(wallet.total_spent),
        daily_xp=stats.daily_xp, today_games=stats.games_today,
    )
    await show(callback, text, InlineKeyboardMarkup(inline_keyboard=[nav_row(lang, "profile")]))
    await safe_answer(callback)


@router.callback_query(ProfCB.filter(F.action == "ref"))
async def referral_view(callback: CallbackQuery, bot: Bot, session: AsyncSession, user: User, lang: str) -> None:
    me = await bot.me()
    link = f"https://t.me/{me.username}?start=ref_{user.id}"
    total, active = await referral_counts(session, user.id)
    reward = await settings_service.get_int(session, "referral_reward_coins")
    text = t(lang, "referral_view", link=link, total=total, active=active, reward=reward,
             welcome=settings.referral_welcome_coins, limit=settings.referral_daily_limit)
    await show(callback, text, InlineKeyboardMarkup(inline_keyboard=[nav_row(lang, "profile")]))
    await safe_answer(callback)
