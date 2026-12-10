"""🎮 GAMING CENTER"""
from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from data.catalog import GAMES_BY_CODE
from data.content import QUIZ, RIDDLES, TRUE_FALSE, loc
from database.models import GameSession, User
from database.repositories import get_stats
from handlers.common import reward_lines, safe_answer, show
from keyboards.callbacks import GameCB, Nav
from keyboards.inline import after_game, games_menu, giveup_kb, math_menu, quiz_options, true_false_options
from locales import t
from services import game_service
from services.game_service import GameOutcome
from states.states import GameStates
from utils.helpers import esc

router = Router(name="games")
logger = logging.getLogger(__name__)

TEXT_GAMES = {"math_easy", "math_medium", "math_hard", "word", "riddle", "guess", "daily_challenge"}


@router.callback_query(Nav.filter(F.to == "games"))
async def games_home(callback: CallbackQuery, state: FSMContext, session: AsyncSession, user: User, lang: str) -> None:
    await state.clear()
    stats = await get_stats(session, user.id)
    done = await game_service.daily_challenge_done(session, user.id)
    text = t(lang, "games_menu", played=stats.games_played, won=stats.games_won, today=stats.games_today)
    await show(callback, text, games_menu(lang, done))
    await safe_answer(callback)


@router.callback_query(GameCB.filter(F.action == "math"))
async def games_math(callback: CallbackQuery, lang: str) -> None:
    await show(callback, t(lang, "math_choose"), math_menu(lang))
    await safe_answer(callback)


def render_game(lang: str, gs: GameSession) -> str:
    state = gs.state
    limit = GAMES_BY_CODE[gs.game_code]["time_limit"]
    code = gs.game_code
    if code == "quiz":
        return t(lang, "quiz_question", question=esc(loc(QUIZ[state["q"]]["q"], lang)), sec=limit)
    if code == "truefalse":
        return t(lang, "tf_question", statement=esc(loc(TRUE_FALSE[state["s"]]["s"], lang)), sec=limit)
    if code.startswith("math_"):
        return t(lang, "math_question", expr=state["expr"], level=t(lang, code), sec=limit)
    if code == "daily_challenge":
        return t(lang, "daily_challenge_question", expr=state["expr"], sec=limit)
    if code == "word":
        return t(lang, "word_question", letters=state["scrambled"], sec=limit)
    if code == "riddle":
        return t(lang, "riddle_question", riddle=esc(loc(RIDDLES[state["r"]]["q"], lang)), sec=limit)
    if code == "guess":
        return t(lang, "guess_question", attempts=state["max"])
    return ""


def correct_answer_text(lang: str, gs: GameSession) -> str:
    state = gs.state
    code = gs.game_code
    if code == "quiz":
        question = QUIZ[state["q"]]
        original = state["order"][state["answer"]]
        return str(loc(question["options"][original], lang))
    if code == "truefalse":
        return t(lang, "btn_true" if state["answer"] else "btn_false")
    if code.startswith("math_") or code == "daily_challenge":
        return str(state["answer"])
    if code == "word":
        return state["word"].upper()
    if code == "riddle":
        answers = RIDDLES[state["r"]]["a"]
        return (answers.get(lang) or answers["uz"])[0]
    if code == "guess":
        return str(state["secret"])
    return ""


@router.callback_query(GameCB.filter(F.action == "start"))
async def game_start(callback: CallbackQuery, callback_data: GameCB, state: FSMContext,
                     session: AsyncSession, user: User, lang: str) -> None:
    code = callback_data.value
    if code not in GAMES_BY_CODE:
        await safe_answer(callback, t(lang, "error_generic"), alert=True)
        return
    gs = await game_service.start_game(session, user.id, code, lang)
    if gs is None:
        key = "daily_challenge_done" if code == "daily_challenge" else "game_unavailable"
        await safe_answer(callback, t(lang, key), alert=True)
        return
    await session.commit()

    text = render_game(lang, gs)
    if code == "quiz":
        await state.clear()
        await show(callback, text, quiz_options(lang, gs.state, gs.id))
    elif code == "truefalse":
        await state.clear()
        await show(callback, text, true_false_options(lang, gs.id))
    else:
        await state.set_state(GameStates.answering)
        await state.update_data(game_sid=gs.id)
        await show(callback, text, giveup_kb(lang, gs.id))
    await safe_answer(callback)


async def _send_outcome(target: Message | CallbackQuery, bot: Bot, lang: str, outcome: GameOutcome,
                        state: FSMContext, session: AsyncSession) -> None:
    gs = outcome.session
    if outcome.status == "invalid" or gs is None:
        await state.clear()
        await show(target, t(lang, "game_invalid"), after_game(lang, "quiz"))
        return

    if outcome.status == "continue":
        if outcome.hint == "range":
            text = t(lang, "guess_range")
        else:
            left = int(gs.state["max"]) - int(gs.state["attempts"])
            text = t(lang, "guess_" + outcome.hint, left=left)
        await show(target, text, giveup_kb(lang, gs.id))
        return

    await state.clear()
    answer = esc(correct_answer_text(lang, gs))
    if outcome.status == "won":
        text = t(lang, "game_won")
    elif outcome.status == "expired":
        text = t(lang, "game_expired", answer=answer)
    else:
        text = t(lang, "game_lost", answer=answer)
    rewards = reward_lines(lang, outcome.xp, outcome.coins, outcome.achievements)
    if rewards:
        text += "\n\n" + rewards
    if outcome.coin_limit_reached:
        text += "\n" + t(lang, "game_coin_limit")
    if outcome.referral:
        text += "\n" + t(lang, "referral_welcome_bonus", coins=outcome.referral.welcome_coins)
        if outcome.referral.coins:
            referrer = await session.get(User, outcome.referral.referrer_id)
            ref_lang = referrer.language if referrer else lang
            try:
                await bot.send_message(
                    outcome.referral.referrer_id,
                    t(ref_lang, "referral_activated", coins=outcome.referral.coins),
                )
            except Exception:
                logger.info("Referal egasiga xabar yuborilmadi")
    await show(target, text, after_game(lang, gs.game_code))


@router.callback_query(GameCB.filter(F.action == "ans"))
async def game_answer_button(callback: CallbackQuery, callback_data: GameCB, bot: Bot, state: FSMContext,
                             session: AsyncSession, user: User, lang: str) -> None:
    outcome = await game_service.answer(session, user.id, callback_data.sid, callback_data.value)
    await session.commit()
    await _send_outcome(callback, bot, lang, outcome, state, session)
    await safe_answer(callback, "✅" if outcome.status == "won" else None)


@router.callback_query(GameCB.filter(F.action == "giveup"))
async def game_giveup(callback: CallbackQuery, callback_data: GameCB, bot: Bot, state: FSMContext,
                      session: AsyncSession, user: User, lang: str) -> None:
    outcome = await game_service.give_up(session, user.id, callback_data.sid)
    await session.commit()
    await _send_outcome(callback, bot, lang, outcome, state, session)
    await safe_answer(callback)


@router.message(GameStates.answering, F.text, ~F.text.startswith("/"))
async def game_answer_text(message: Message, bot: Bot, state: FSMContext, session: AsyncSession,
                           user: User, lang: str) -> None:
    data = await state.get_data()
    sid = int(data.get("game_sid", 0))
    value = (message.text or "")[:100]
    outcome = await game_service.answer(session, user.id, sid, value)
    await session.commit()
    await _send_outcome(message, bot, lang, outcome, state, session)


@router.message(GameStates.answering, ~F.text)
async def game_answer_non_text(message: Message, lang: str) -> None:
    await message.answer(t(lang, "game_text_only"))
