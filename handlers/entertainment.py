"""🌌 ENTERTAINMENT"""
from __future__ import annotations

import random

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from data.content import FACTS, INSPIRATION, JOKES, PERSONALITY_QUESTIONS, PERSONALITY_RESULTS, QUESTIONS, loc
from handlers.common import safe_answer, show
from keyboards.callbacks import FunCB, Nav
from keyboards.inline import fun_menu, fun_more, personality_options, rps_kb
from locales import t
from services.game_logic import rps_result
from utils.helpers import esc, today_local

router = Router(name="entertainment")
_rng = random.SystemRandom()

RPS_ICONS = {"rock": "🪨", "scissors": "✂️", "paper": "📄"}


@router.callback_query(Nav.filter(F.to == "fun"))
async def fun_home(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.clear()
    await show(callback, t(lang, "fun_menu"), fun_menu(lang))
    await safe_answer(callback)


async def _random_item(state: FSMContext, key: str, items: list) -> dict:
    """Ketma-ket bir xil element chiqmasligi uchun oxirgisini eslab qoladi."""
    data = await state.get_data()
    last = data.get(f"last_{key}")
    choices = [i for i in range(len(items)) if i != last] or list(range(len(items)))
    index = _rng.choice(choices)
    await state.update_data(**{f"last_{key}": index})
    return items[index]


@router.callback_query(FunCB.filter(F.action == "fact"))
async def fun_fact(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    item = await _random_item(state, "fact", FACTS)
    await show(callback, t(lang, "fact_title") + "\n\n" + esc(loc(item, lang)), fun_more(lang, "fact"))
    await safe_answer(callback)


@router.callback_query(FunCB.filter(F.action == "question"))
async def fun_question(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    item = await _random_item(state, "question", QUESTIONS)
    await show(callback, t(lang, "question_title") + "\n\n" + esc(loc(item, lang)), fun_more(lang, "question"))
    await safe_answer(callback)


@router.callback_query(FunCB.filter(F.action == "joke"))
async def fun_joke(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    item = await _random_item(state, "joke", JOKES)
    await show(callback, t(lang, "joke_title") + "\n\n" + esc(loc(item, lang)), fun_more(lang, "joke"))
    await safe_answer(callback)


@router.callback_query(FunCB.filter(F.action == "inspire"))
async def fun_inspire(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    data = await state.get_data()
    if not data.get("inspire_seen_daily"):
        # Birinchi bosishda — kunning ilhom so'zi (hamma uchun bir xil)
        item = INSPIRATION[today_local().toordinal() % len(INSPIRATION)]
        await state.update_data(inspire_seen_daily=True)
        title = t(lang, "inspire_daily_title")
    else:
        item = await _random_item(state, "inspire", INSPIRATION)
        title = t(lang, "inspire_title")
    await show(callback, title + "\n\n" + esc(loc(item, lang)), fun_more(lang, "inspire"))
    await safe_answer(callback)


# ------------------------------------------------------------------ shaxsiyat testi
@router.callback_query(FunCB.filter(F.action == "pers"))
async def personality_start(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.update_data(pers_scores=[0, 0, 0, 0], pers_step=0)
    await _personality_question(callback, lang, 0)
    await safe_answer(callback)


async def _personality_question(callback: CallbackQuery, lang: str, index: int) -> None:
    q = PERSONALITY_QUESTIONS[index]
    text = t(lang, "personality_question", n=index + 1, total=len(PERSONALITY_QUESTIONS), question=loc(q["q"], lang))
    await show(callback, text, personality_options(lang, index))


@router.callback_query(FunCB.filter(F.action == "pans"))
async def personality_answer(callback: CallbackQuery, callback_data: FunCB, state: FSMContext, lang: str) -> None:
    try:
        q_index, option = (int(x) for x in callback_data.value.split("-"))
    except ValueError:
        await safe_answer(callback, t(lang, "error_generic"), alert=True)
        return
    data = await state.get_data()
    step = data.get("pers_step")
    scores = list(data.get("pers_scores") or [0, 0, 0, 0])
    if step is None or q_index != step or not 0 <= option < 4:
        # eski tugma bosildi — testni qaytadan boshlaymiz
        await personality_start(callback, state, lang)
        return
    scores[option] += 1
    step += 1
    if step >= len(PERSONALITY_QUESTIONS):
        await state.update_data(pers_scores=None, pers_step=None)
        winner = max(range(4), key=lambda i: (scores[i], -i))
        text = t(lang, "personality_result") + "\n\n" + loc(PERSONALITY_RESULTS[winner], lang)
        await show(callback, text, fun_more(lang, "pers"))
    else:
        await state.update_data(pers_scores=scores, pers_step=step)
        await _personality_question(callback, lang, step)
    await safe_answer(callback)


# ------------------------------------------------------------------ tosh-qaychi-qog'oz
@router.callback_query(FunCB.filter(F.action == "rps"))
async def rps_start(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.update_data(rps_score=[0, 0])
    await show(callback, t(lang, "rps_start"), rps_kb(lang))
    await safe_answer(callback)


@router.callback_query(FunCB.filter(F.action == "rpsplay"))
async def rps_play(callback: CallbackQuery, callback_data: FunCB, state: FSMContext, lang: str) -> None:
    move = callback_data.value
    if move not in RPS_ICONS:
        await safe_answer(callback, t(lang, "error_generic"), alert=True)
        return
    bot_move = _rng.choice(list(RPS_ICONS))
    result = rps_result(move, bot_move)
    data = await state.get_data()
    score = list(data.get("rps_score") or [0, 0])
    if result == "win":
        score[0] += 1
    elif result == "lose":
        score[1] += 1
    await state.update_data(rps_score=score)
    text = t(lang, "rps_round", you=RPS_ICONS[move], bot=RPS_ICONS[bot_move], result=t(lang, f"rps_{result}"),
             score_you=score[0], score_bot=score[1])
    await show(callback, text, rps_kb(lang))
    await safe_answer(callback)
