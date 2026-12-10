"""🔐 ADMIN PANEL — faqat ADMIN_IDS dagi raqamli Telegram ID lar uchun."""
from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

from aiogram import Bot, F, Router
from aiogram.filters import BaseFilter, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, Message, TelegramObject
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from config import settings
from database.models import User
from database.repositories import get_stats, get_wallet, refresh_user
from handlers.common import clamp_page, safe_answer, show, total_pages
from keyboards.callbacks import AdmCB, Nav
from keyboards.inline import admin_back, admin_menu, admin_user_card, confirm_kb
from keyboards.main import nav_row, pagination_row
from locales import t
from services import admin_service, economy_service, settings_service
from services.economy_service import InsufficientFunds
from states.states import AdminStates
from utils.helpers import display_name, esc, fmt_date, fmt_num
from utils.validators import parse_int

logger = logging.getLogger(__name__)
router = Router(name="admin")

_background_tasks: set[asyncio.Task] = set()
USERS_PER_PAGE = 10
ERRORS_PER_PAGE = 5
LOGS_PER_PAGE = 10


class IsAdmin(BaseFilter):
    """Admin huquqi faqat raqamli ID orqali tekshiriladi (username emas)."""

    async def __call__(self, event: TelegramObject, event_from_user: Any = None) -> bool:
        return event_from_user is not None and admin_service.is_admin(event_from_user.id)


router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())


async def _admin_home_text(session: AsyncSession, lang: str) -> tuple[str, bool]:
    maint = await settings_service.is_maintenance(session)
    return t(lang, "adm_menu", maint=t(lang, "on" if maint else "off")), maint


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext, session: AsyncSession, lang: str) -> None:
    await state.clear()
    text, maint = await _admin_home_text(session, lang)
    await message.answer(text, reply_markup=admin_menu(lang, maint))


@router.callback_query(Nav.filter(F.to == "admin"))
async def admin_home(callback: CallbackQuery, state: FSMContext, session: AsyncSession, lang: str) -> None:
    await state.clear()
    text, maint = await _admin_home_text(session, lang)
    await show(callback, text, admin_menu(lang, maint))
    await safe_answer(callback)


# ------------------------------------------------------------------ statistika
@router.callback_query(AdmCB.filter(F.action == "stats"))
async def adm_stats(callback: CallbackQuery, session: AsyncSession, lang: str) -> None:
    s = await admin_service.collect_stats(session)
    text = t(lang, "adm_stats", total=fmt_num(s.total_users), today=fmt_num(s.active_today),
             week=fmt_num(s.active_week), new=fmt_num(s.new_today), banned=s.banned, blocked=s.blocked,
             games_today=fmt_num(s.games_today), games_total=fmt_num(s.games_total), ai=fmt_num(s.ai_total),
             coins=fmt_num(s.coins_in_circulation), tx=fmt_num(s.tx_today))
    await show(callback, text, admin_back(lang))
    await safe_answer(callback)


@router.callback_query(AdmCB.filter(F.action == "db"))
async def adm_db(callback: CallbackQuery, session: AsyncSession, lang: str) -> None:
    rows, size = await admin_service.database_stats(session)
    lines = [t(lang, "adm_db_title", size=size), ""]
    lines += [f"• <code>{name}</code>: {fmt_num(count)}" for name, count in rows]
    await show(callback, "\n".join(lines), admin_back(lang))
    await safe_answer(callback)


# ------------------------------------------------------------------ broadcast
@router.callback_query(AdmCB.filter(F.action == "bc"))
async def adm_broadcast(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.set_state(AdminStates.broadcast)
    await show(callback, t(lang, "adm_bc_prompt"), admin_back(lang))
    await safe_answer(callback)


@router.message(AdminStates.broadcast)
async def adm_broadcast_message(message: Message, state: FSMContext, lang: str) -> None:
    if message.text and message.text.startswith("/"):
        await state.clear()
        await message.answer(t(lang, "cancelled"), reply_markup=admin_back(lang))
        return
    await state.set_state(AdminStates.broadcast_confirm)
    await state.update_data(bc_chat=message.chat.id, bc_msg=message.message_id)
    await message.answer(t(lang, "adm_bc_preview"))
    await message.copy_to(message.chat.id)
    await message.answer(
        t(lang, "adm_bc_confirm"),
        reply_markup=confirm_kb(lang, AdmCB(action="bcgo").pack(), Nav(to="admin").pack()),
    )


SERVERLESS_BROADCAST_SECONDS = 40  # Vercel funksiyasi vaqt chegarasidan oshmasligi uchun


async def _broadcast_chunk(callback: CallbackQuery, bot: Bot, state: FSMContext,
                           session_maker: async_sessionmaker[AsyncSession], lang: str,
                           chat_id: int, msg_id: int, start_after: int) -> None:
    """Serverless rejim: tarqatishni vaqt chegarasi ichida bajaradi, kerak bo'lsa davom ettirish tugmasini beradi."""
    await show(callback, t(lang, "adm_bc_started_inline"), None)
    report = await admin_service.broadcast(
        bot, session_maker, chat_id, msg_id,
        start_after=start_after, deadline=time.monotonic() + SERVERLESS_BROADCAST_SECONDS,
    )
    text = t(lang, "adm_bc_done", total=report.total, sent=report.sent, failed=report.failed, blocked=report.blocked)
    if report.finished:
        await state.update_data(bc_chat=None, bc_msg=None)
        await show(callback, text, admin_back(lang))
        return
    await state.update_data(bc_chat=chat_id, bc_msg=msg_id)
    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(text=t(lang, "adm_btn_bc_continue"),
                                callback_data=AdmCB(action="bccont", value=str(report.last_id)).pack()))
    kb.row(*nav_row(lang, "admin"))
    await show(callback, text + "\n\n" + t(lang, "adm_bc_partial"), kb.as_markup())


@router.callback_query(AdminStates.broadcast_confirm, AdmCB.filter(F.action == "bcgo"))
async def adm_broadcast_go(callback: CallbackQuery, bot: Bot, state: FSMContext, session: AsyncSession,
                           session_maker: async_sessionmaker[AsyncSession], lang: str) -> None:
    data = await state.get_data()
    await state.set_state(None)
    chat_id, msg_id = data.get("bc_chat"), data.get("bc_msg")
    if not chat_id or not msg_id:
        await safe_answer(callback, t(lang, "error_generic"), alert=True)
        return
    admin_id = callback.from_user.id
    await admin_service.log_action(session, admin_id, "broadcast", f"message_id={msg_id}")
    await session.commit()
    await safe_answer(callback)

    if settings.serverless:
        # Vercel'da fon vazifalari javobdan keyin to'xtatiladi — shuning uchun qismlab, shu so'rov ichida
        await _broadcast_chunk(callback, bot, state, session_maker, lang, chat_id, msg_id, 0)
        return

    await state.clear()

    async def runner() -> None:
        try:
            report = await admin_service.broadcast(bot, session_maker, chat_id, msg_id)
            await bot.send_message(admin_id, t(lang, "adm_bc_done", total=report.total, sent=report.sent,
                                                failed=report.failed, blocked=report.blocked))
        except Exception:
            logger.exception("Broadcast xatosi")
            await bot.send_message(admin_id, t(lang, "error_generic"))

    task = asyncio.create_task(runner())
    _background_tasks.add(task)
    task.add_done_callback(_background_tasks.discard)
    await show(callback, t(lang, "adm_bc_started"), admin_back(lang))


@router.callback_query(AdmCB.filter(F.action == "bccont"))
async def adm_broadcast_continue(callback: CallbackQuery, callback_data: AdmCB, bot: Bot, state: FSMContext,
                                 session_maker: async_sessionmaker[AsyncSession], lang: str) -> None:
    data = await state.get_data()
    chat_id, msg_id = data.get("bc_chat"), data.get("bc_msg")
    start_after = parse_int(callback_data.value, 0)
    if not chat_id or not msg_id or start_after is None:
        await safe_answer(callback, t(lang, "button_outdated"), alert=True)
        return
    await safe_answer(callback)
    await _broadcast_chunk(callback, bot, state, session_maker, lang, chat_id, msg_id, start_after)


# ------------------------------------------------------------------ foydalanuvchilar
@router.callback_query(AdmCB.filter(F.action == "users"))
async def adm_users(callback: CallbackQuery, callback_data: AdmCB, session: AsyncSession, lang: str) -> None:
    _, total = await admin_service.list_users(session, 0, 1)
    pages = total_pages(total, USERS_PER_PAGE)
    page = clamp_page(callback_data.page, pages)
    users, total = await admin_service.list_users(session, page * USERS_PER_PAGE, USERS_PER_PAGE)
    kb = InlineKeyboardBuilder()
    for u in users:
        flag = "⛔️ " if u.is_banned else ("💤 " if u.is_blocked else "")
        kb.row(InlineKeyboardButton(
            text=f"{flag}{display_name(u.first_name, u.username, u.id)} · L{u.level} · {u.id}",
            callback_data=AdmCB(action="user", value=str(u.id)).pack(),
        ))
    prow = pagination_row(page, pages, lambda p: AdmCB(action="users", page=p).pack())
    if prow:
        kb.row(*prow)
    kb.row(InlineKeyboardButton(text=t(lang, "adm_btn_find"), callback_data=AdmCB(action="find").pack()))
    kb.row(*nav_row(lang, "admin"))
    await show(callback, t(lang, "adm_users_title", total=fmt_num(total)), kb.as_markup())
    await safe_answer(callback)


async def _user_card(session: AsyncSession, user_id: int, lang: str) -> tuple[str, bool] | None:
    u = await refresh_user(session, user_id)
    if u is None:
        return None
    stats = await get_stats(session, user_id)
    wallet = await get_wallet(session, user_id)
    text = t(lang, "adm_user_card", uid=u.id, name=esc(u.first_name or "—"),
             username=("@" + esc(u.username)) if u.username else "—", lang_code=u.language, level=u.level,
             xp=fmt_num(u.xp), coins=fmt_num(wallet.balance), games=stats.games_played, ai=stats.ai_requests,
             reg=fmt_date(u.created_at), last=fmt_date(u.last_active_at),
             status=t(lang, "adm_banned") if u.is_banned else t(lang, "adm_active"))
    return text, u.is_banned


@router.callback_query(AdmCB.filter(F.action == "user"))
async def adm_user(callback: CallbackQuery, callback_data: AdmCB, session: AsyncSession, lang: str) -> None:
    user_id = parse_int(callback_data.value)
    card = await _user_card(session, user_id, lang) if user_id else None
    if card is None:
        await safe_answer(callback, t(lang, "adm_user_not_found"), alert=True)
        return
    await show(callback, card[0], admin_user_card(lang, user_id, card[1]))
    await safe_answer(callback)


@router.callback_query(AdmCB.filter(F.action == "find"))
async def adm_find(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.set_state(AdminStates.find_user)
    await show(callback, t(lang, "adm_find_prompt"), admin_back(lang))
    await safe_answer(callback)


@router.message(AdminStates.find_user, F.text)
async def adm_find_input(message: Message, state: FSMContext, session: AsyncSession, lang: str) -> None:
    query = (message.text or "").strip()
    user_id = parse_int(query, 1)
    if user_id is None and query.startswith("@") and len(query) > 1:
        found = (await session.execute(select(User.id).where(User.username == query[1:64]))).scalar_one_or_none()
        user_id = found
    card = await _user_card(session, user_id, lang) if user_id else None
    if card is None:
        await message.answer(t(lang, "adm_user_not_found"), reply_markup=admin_back(lang))
        return
    await state.clear()
    await message.answer(card[0], reply_markup=admin_user_card(lang, user_id, card[1]))


@router.callback_query(AdmCB.filter(F.action.in_({"ban", "unban"})))
async def adm_ban(callback: CallbackQuery, callback_data: AdmCB, session: AsyncSession, lang: str) -> None:
    user_id = parse_int(callback_data.value)
    if user_id is None:
        await safe_answer(callback, t(lang, "error_generic"), alert=True)
        return
    banned = callback_data.action == "ban"
    if banned and admin_service.is_admin(user_id):
        await safe_answer(callback, t(lang, "adm_cant_ban_admin"), alert=True)
        return
    if not await admin_service.set_ban(session, user_id, banned):
        await safe_answer(callback, t(lang, "adm_user_not_found"), alert=True)
        return
    await admin_service.log_action(session, callback.from_user.id, callback_data.action, f"user={user_id}")
    await session.commit()
    card = await _user_card(session, user_id, lang)
    if card:
        await show(callback, card[0], admin_user_card(lang, user_id, card[1]))
    await safe_answer(callback, "✅")


@router.callback_query(AdmCB.filter(F.action.in_({"addc", "subc"})))
async def adm_coins(callback: CallbackQuery, callback_data: AdmCB, state: FSMContext, lang: str) -> None:
    user_id = parse_int(callback_data.value)
    if user_id is None:
        await safe_answer(callback, t(lang, "error_generic"), alert=True)
        return
    await state.set_state(AdminStates.coins_amount)
    await state.update_data(coins_target=user_id, coins_sign=1 if callback_data.action == "addc" else -1)
    await show(callback, t(lang, "adm_coins_prompt"), admin_back(lang))
    await safe_answer(callback)


@router.message(AdminStates.coins_amount, F.text)
async def adm_coins_input(message: Message, state: FSMContext, session: AsyncSession, lang: str) -> None:
    amount = parse_int(message.text, 1, 1_000_000_000)
    if amount is None:
        await message.answer(t(lang, "adm_bad_number"))
        return
    data = await state.get_data()
    target, sign = int(data["coins_target"]), int(data["coins_sign"])
    if await refresh_user(session, target) is None:
        await state.clear()
        await message.answer(t(lang, "adm_user_not_found"), reply_markup=admin_back(lang))
        return
    try:
        balance = await economy_service.change_balance(session, target, sign * amount, "admin",
                                                       f"Admin {message.from_user.id}")
    except InsufficientFunds:
        await message.answer(t(lang, "adm_not_enough"))
        return
    await admin_service.log_action(session, message.from_user.id, "coins", f"user={target} amount={sign * amount}")
    await session.commit()
    await state.clear()
    card = await _user_card(session, target, lang)
    await message.answer(t(lang, "adm_coins_done", balance=fmt_num(balance)))
    if card:
        await message.answer(card[0], reply_markup=admin_user_card(lang, target, card[1]))


# ------------------------------------------------------------------ texnik rejim
@router.callback_query(AdmCB.filter(F.action == "maint"))
async def adm_maintenance(callback: CallbackQuery, callback_data: AdmCB, session: AsyncSession, lang: str) -> None:
    enabled = callback_data.value == "1"
    await settings_service.set_maintenance(session, enabled)
    await admin_service.log_action(session, callback.from_user.id, "maintenance", "on" if enabled else "off")
    await session.commit()
    text, maint = await _admin_home_text(session, lang)
    await show(callback, text, admin_menu(lang, maint))
    await safe_answer(callback, t(lang, "adm_maint_on" if enabled else "adm_maint_off"), alert=True)


# ------------------------------------------------------------------ bot sozlamalari
@router.callback_query(AdmCB.filter(F.action == "settings"))
async def adm_settings(callback: CallbackQuery, state: FSMContext, session: AsyncSession, lang: str) -> None:
    await state.clear()
    kb = InlineKeyboardBuilder()
    lines = [t(lang, "adm_settings_title"), ""]
    for key in settings_service.EDITABLE:
        value = await settings_service.get_int(session, key)
        lines.append(f"• {t(lang, 'set_' + key)}: <b>{fmt_num(value)}</b>")
        kb.row(InlineKeyboardButton(text=f"✏️ {t(lang, 'set_' + key)}",
                                    callback_data=AdmCB(action="set", value=key).pack()))
    kb.row(*nav_row(lang, "admin"))
    await show(callback, "\n".join(lines), kb.as_markup())
    await safe_answer(callback)


@router.callback_query(AdmCB.filter(F.action == "set"))
async def adm_setting_edit(callback: CallbackQuery, callback_data: AdmCB, state: FSMContext, lang: str) -> None:
    key = callback_data.value
    if key not in settings_service.EDITABLE:
        await safe_answer(callback, t(lang, "error_generic"), alert=True)
        return
    _, low, high = settings_service.EDITABLE[key]
    await state.set_state(AdminStates.setting_value)
    await state.update_data(setting_key=key)
    await show(callback, t(lang, "adm_setting_prompt", name=t(lang, "set_" + key), low=low, high=fmt_num(high)),
               admin_back(lang))
    await safe_answer(callback)


@router.message(AdminStates.setting_value, F.text)
async def adm_setting_input(message: Message, state: FSMContext, session: AsyncSession, lang: str) -> None:
    key = (await state.get_data()).get("setting_key")
    if key not in settings_service.EDITABLE:
        await state.clear()
        return
    _, low, high = settings_service.EDITABLE[key]
    value = parse_int(message.text, low, high)
    if value is None:
        await message.answer(t(lang, "adm_bad_number"))
        return
    await settings_service.set_value(session, key, str(value))
    await admin_service.log_action(session, message.from_user.id, "setting", f"{key}={value}")
    await session.commit()
    await state.clear()
    await message.answer(t(lang, "adm_setting_saved", name=t(lang, "set_" + key), value=fmt_num(value)),
                         reply_markup=admin_back(lang))


# ------------------------------------------------------------------ loglar
@router.callback_query(AdmCB.filter(F.action == "errors"))
async def adm_errors(callback: CallbackQuery, callback_data: AdmCB, session: AsyncSession, lang: str) -> None:
    _, total = await admin_service.list_errors(session, 0, 1)
    pages = total_pages(total, ERRORS_PER_PAGE)
    page = clamp_page(callback_data.page, pages)
    rows, total = await admin_service.list_errors(session, page * ERRORS_PER_PAGE, ERRORS_PER_PAGE)
    lines = [t(lang, "adm_errors_title", total=fmt_num(total)), ""]
    if not rows:
        lines.append(t(lang, "adm_no_errors"))
    for row in rows:
        lines.append(f"🔻 <b>#{row.id}</b> · {fmt_date(row.created_at)} · user {row.user_id or '—'}")
        lines.append(f"<code>{esc(row.error_type)}: {esc(row.message[:300])}</code>")
        lines.append("")
    kb = InlineKeyboardBuilder()
    prow = pagination_row(page, pages, lambda p: AdmCB(action="errors", page=p).pack())
    if prow:
        kb.row(*prow)
    kb.row(*nav_row(lang, "admin"))
    await show(callback, "\n".join(lines), kb.as_markup())
    await safe_answer(callback)


@router.callback_query(AdmCB.filter(F.action == "logs"))
async def adm_logs(callback: CallbackQuery, callback_data: AdmCB, session: AsyncSession, lang: str) -> None:
    _, total = await admin_service.list_admin_logs(session, 0, 1)
    pages = total_pages(total, LOGS_PER_PAGE)
    page = clamp_page(callback_data.page, pages)
    rows, total = await admin_service.list_admin_logs(session, page * LOGS_PER_PAGE, LOGS_PER_PAGE)
    lines = [t(lang, "adm_logs_title", total=fmt_num(total)), ""]
    if not rows:
        lines.append(t(lang, "adm_no_logs"))
    for row in rows:
        lines.append(f"• {fmt_date(row.created_at)} · <code>{row.admin_id}</code> · <b>{esc(row.action)}</b> {esc(row.details[:80])}")
    kb = InlineKeyboardBuilder()
    prow = pagination_row(page, pages, lambda p: AdmCB(action="logs", page=p).pack())
    if prow:
        kb.row(*prow)
    kb.row(*nav_row(lang, "admin"))
    await show(callback, "\n".join(lines), kb.as_markup())
    await safe_answer(callback)
