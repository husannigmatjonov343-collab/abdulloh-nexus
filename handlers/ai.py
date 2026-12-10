"""🤖 AI CENTER"""
from __future__ import annotations

import logging
import time

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from aiogram.utils.chat_action import ChatActionSender
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database.models import User
from database.repositories import get_stats
from handlers.common import reward_lines, safe_answer, show
from keyboards.callbacks import AiCB, Nav
from keyboards.inline import ai_menu, ai_session, ai_translate_targets
from services import achievement_service, settings_service
from services.ai_service import AI_MODES, TRANSLATE_TARGETS, AIServiceError, ai_service
from services.reward_service import add_mission_progress
from states.states import AIStates
from locales import t
from utils.helpers import esc, split_text
from utils.validators import MAX_AI_INPUT, clean_text

router = Router(name="ai")
logger = logging.getLogger(__name__)

HISTORY_MODES = {"chat", "assistant", "code", "creative"}


async def _remaining(session: AsyncSession, user_id: int, is_admin: bool) -> str:
    if is_admin:
        return "∞"
    stats = await get_stats(session, user_id)
    limit = await settings_service.get_int(session, "ai_daily_limit")
    return str(max(0, limit - stats.ai_today))


@router.callback_query(Nav.filter(F.to == "ai"))
async def ai_home(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User,
                  lang: str, is_admin: bool) -> None:
    await state.clear()
    status = t(lang, "ai_on") if ai_service.enabled else t(lang, "ai_off")
    text = t(lang, "ai_menu", status=status, left=await _remaining(session, user.id, is_admin))
    await show(callback, text, ai_menu(lang))
    await safe_answer(callback)


@router.callback_query(AiCB.filter(F.action == "mode"))
async def ai_mode(callback: CallbackQuery, callback_data: AiCB, state: FSMContext, lang: str) -> None:
    mode = callback_data.value
    if mode not in AI_MODES:
        await safe_answer(callback, t(lang, "error_generic"), alert=True)
        return
    if not ai_service.enabled:
        await safe_answer(callback, t(lang, "ai_disabled"), alert=True)
        return
    if mode == "translate":
        await show(callback, t(lang, "ai_choose_target"), ai_translate_targets(lang))
        await safe_answer(callback)
        return
    await state.set_state(AIStates.chatting)
    await state.update_data(ai_mode=mode, ai_target=None, ai_history=[])
    await show(callback, t(lang, "ai_mode_started", mode=t(lang, "ai_mode_" + mode), hint=t(lang, "ai_hint_" + mode)),
               ai_session(lang))
    await safe_answer(callback)


@router.callback_query(AiCB.filter(F.action == "target"))
async def ai_target(callback: CallbackQuery, callback_data: AiCB, state: FSMContext, lang: str) -> None:
    target = callback_data.value
    if target not in TRANSLATE_TARGETS or not ai_service.enabled:
        await safe_answer(callback, t(lang, "error_generic"), alert=True)
        return
    await state.set_state(AIStates.chatting)
    await state.update_data(ai_mode="translate", ai_target=target, ai_history=[])
    await show(callback, t(lang, "ai_mode_started", mode=t(lang, "ai_mode_translate") + f" → {target.upper()}",
                           hint=t(lang, "ai_hint_translate")), ai_session(lang))
    await safe_answer(callback)


@router.callback_query(AiCB.filter(F.action == "reset"))
async def ai_reset(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.update_data(ai_history=[])
    await safe_answer(callback, t(lang, "ai_history_cleared"))


@router.callback_query(AiCB.filter(F.action == "stop"))
async def ai_stop(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User,
                  lang: str, is_admin: bool) -> None:
    await ai_home(callback, state, session, user, lang, is_admin)


@router.message(AIStates.chatting, F.text, ~F.text.startswith("/"))
async def ai_message(message: Message, bot: Bot, state: FSMContext, session: AsyncSession, user: User,
                     lang: str, is_admin: bool) -> None:
    text = clean_text(message.text, MAX_AI_INPUT)
    if text is None:
        await message.answer(t(lang, "ai_too_long", max=MAX_AI_INPUT))
        return

    data = await state.get_data()
    mode = data.get("ai_mode", "chat")
    target = data.get("ai_target")
    history: list[dict] = data.get("ai_history", []) if mode in HISTORY_MODES else []

    # Cooldown
    now = time.time()
    if not is_admin and now - float(data.get("ai_last", 0)) < settings.ai_cooldown_seconds:
        await message.answer(t(lang, "ai_cooldown"))
        return

    # Kunlik limitni oldindan band qilish
    stats = await get_stats(session, user.id)
    limit = await settings_service.get_int(session, "ai_daily_limit")
    if not is_admin and stats.ai_today >= limit:
        await message.answer(t(lang, "ai_limit", limit=limit))
        return
    stats.ai_today += 1
    await state.update_data(ai_last=now)
    await session.commit()  # AI javobini kutayotganda DB ulanishini band qilmaslik uchun

    try:
        async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
            reply = await ai_service.ask(mode, text, lang, history, target)
    except AIServiceError as exc:
        stats = await get_stats(session, user.id)
        stats.ai_today = max(0, stats.ai_today - 1)  # muvaffaqiyatsiz so'rov limitdan ayirilmaydi
        await session.commit()
        await message.answer(t(lang, f"ai_error_{exc.kind}"), reply_markup=ai_session(lang))
        return

    stats = await get_stats(session, user.id)
    stats.ai_requests += 1
    await add_mission_progress(session, user.id, "use_ai")
    unlocked = await achievement_service.check_and_award(session, user.id)
    await session.commit()

    if mode in HISTORY_MODES:
        history = (history + [{"role": "user", "content": text}, {"role": "assistant", "content": reply}])
        await state.update_data(ai_history=history[-settings.ai_history_size:])

    chunks = split_text(esc(reply), 3900)
    for i, chunk in enumerate(chunks):
        is_last = i == len(chunks) - 1
        await message.answer(chunk, reply_markup=ai_session(lang) if is_last else None)
    extra = reward_lines(lang, achievements=unlocked)
    if extra:
        await message.answer(extra)


@router.message(AIStates.chatting, ~F.text)
async def ai_non_text(message: Message, lang: str) -> None:
    await message.answer(t(lang, "ai_text_only"), reply_markup=ai_session(lang))
