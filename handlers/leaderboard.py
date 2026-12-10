"""🏆 LEADERBOARD — global reyting, kunlik musobaqa, referal reytingi."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Referral, User, UserStats, Wallet
from database.repositories import refresh_user, user_rank_by_xp
from handlers.common import clamp_page, safe_answer, show, total_pages
from keyboards.callbacks import LbCB, Nav
from keyboards.inline import leaderboard_tabs
from keyboards.main import nav_row, pagination_row
from locales import t
from utils.helpers import display_name, esc, fmt_num, medal, today_local

router = Router(name="leaderboard")

PER_PAGE = 10
MAX_ENTRIES = 100  # top-100
BOARDS = ("xp", "coins", "today", "ref")


async def _board_rows(session: AsyncSession, board: str, offset: int, limit: int) -> tuple[list[tuple], int]:
    """[(user_id, first_name, username, badge, value)], jami"""
    active = User.is_banned.is_(False)
    if board == "xp":
        base = select(User.id, User.first_name, User.username, User.badge, User.xp).where(active, User.xp > 0)
        order = (User.xp.desc(), User.id)
    elif board == "coins":
        base = (select(User.id, User.first_name, User.username, User.badge, Wallet.balance)
                .join(Wallet, Wallet.user_id == User.id).where(active, Wallet.balance > 0))
        order = (Wallet.balance.desc(), User.id)
    elif board == "today":
        base = (select(User.id, User.first_name, User.username, User.badge, UserStats.daily_xp)
                .join(UserStats, UserStats.user_id == User.id)
                .where(active, UserStats.stats_date == today_local(), UserStats.daily_xp > 0))
        order = (UserStats.daily_xp.desc(), User.id)
    else:  # ref
        counts = (select(Referral.referrer_id.label("uid"), func.count().label("cnt"))
                  .where(Referral.rewarded.is_(True)).group_by(Referral.referrer_id).subquery())
        base = (select(User.id, User.first_name, User.username, User.badge, counts.c.cnt)
                .join(counts, counts.c.uid == User.id).where(active))
        order = (counts.c.cnt.desc(), User.id)

    total = int(await session.scalar(select(func.count()).select_from(base.subquery())) or 0)
    rows = (await session.execute(base.order_by(*order).offset(offset).limit(limit))).all()
    return [tuple(r) for r in rows], min(total, MAX_ENTRIES)


@router.callback_query(Nav.filter(F.to == "leaderboard"))
async def leaderboard_home(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user, lang: str) -> None:
    await state.clear()
    await _render(callback, session, user.id, lang, "xp", 0)
    await safe_answer(callback)


@router.callback_query(LbCB.filter())
async def leaderboard_page(callback: CallbackQuery, callback_data: LbCB, session: AsyncSession, user, lang: str) -> None:
    board = callback_data.board if callback_data.board in BOARDS else "xp"
    await _render(callback, session, user.id, lang, board, callback_data.page)
    await safe_answer(callback)


async def _render(callback: CallbackQuery, session: AsyncSession, user_id: int, lang: str, board: str, page: int) -> None:
    _, total = await _board_rows(session, board, 0, 1)
    pages = total_pages(total, PER_PAGE)
    page = clamp_page(page, pages)
    rows, total = await _board_rows(session, board, page * PER_PAGE, PER_PAGE)

    unit = {"xp": "XP", "coins": "💰", "today": "XP", "ref": "👥"}[board]
    lines = [t(lang, f"lb_title_{board}"), ""]
    if not rows:
        lines.append(t(lang, "lb_empty"))
    for i, (uid, first_name, username, badge, value) in enumerate(rows):
        rank = page * PER_PAGE + i + 1
        name = esc(display_name(first_name, username, uid))
        me = " ⬅️" if uid == user_id else ""
        lines.append(f"{medal(rank)} {badge or ''}{name} — <b>{fmt_num(value)}</b> {unit}{me}")

    me_user = await refresh_user(session, user_id)
    if board == "xp" and me_user is not None:
        rank = await user_rank_by_xp(session, me_user)
        lines += ["", t(lang, "lb_your_rank", rank=rank, xp=fmt_num(me_user.xp))]
    if board == "today":
        lines += ["", t(lang, "lb_today_hint")]

    kb = InlineKeyboardBuilder()
    tabs = leaderboard_tabs(lang, board)
    kb.row(*tabs[:2])
    kb.row(*tabs[2:])
    prow = pagination_row(page, pages, lambda p: LbCB(board=board, page=p).pack())
    if prow:
        kb.row(*prow)
    kb.row(*nav_row(lang))
    await show(callback, "\n".join(lines), kb.as_markup())
