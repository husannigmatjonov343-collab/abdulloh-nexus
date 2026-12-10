"""O'yin sessiyalari: boshlash, javobni tekshirish, mukofot berish.

To'g'ri javob faqat serverda (game_sessions.state) saqlanadi — foydalanuvchi
callback ma'lumotlarini o'zgartirib aldab o'ta olmaydi.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import timedelta

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from data.catalog import GAMES_BY_CODE
from data.content import RIDDLES
from database.models import GameSession
from database.repositories import get_game, get_stats
from services import achievement_service, economy_service, referral_service, settings_service
from services.achievement_service import Unlocked
from services.economy_service import XpResult
from services.game_logic import (
    build_quiz,
    build_true_false,
    check_riddle,
    daily_challenge_problem,
    generate_math,
    guess_feedback,
    normalize_answer,
    pick_word,
    scramble_word,
)
from services.referral_service import ActivationResult
from services.reward_service import _ensure_row, _get_mission_row, add_mission_progress
from utils.helpers import as_aware, now_utc, today_local

GUESS_MAX_ATTEMPTS = 7
_rng = random.SystemRandom()


@dataclass
class GameOutcome:
    status: str  # won | lost | expired | invalid | continue
    session: GameSession | None = None
    hint: str = ""
    xp: XpResult | None = None
    coins: int = 0
    achievements: list[Unlocked] = field(default_factory=list)
    referral: ActivationResult | None = None
    coin_limit_reached: bool = False


async def _expire_active(session: AsyncSession, user_id: int) -> None:
    await session.execute(
        update(GameSession)
        .where(GameSession.user_id == user_id, GameSession.status == "active")
        .values(status="expired", finished_at=now_utc())
        .execution_options(synchronize_session=False)
    )


async def daily_challenge_done(session: AsyncSession, user_id: int) -> bool:
    row = await _get_mission_row(session, user_id, "daily_challenge", today_local())
    return row is not None and row.progress > 0


async def start_game(session: AsyncSession, user_id: int, code: str, lang: str) -> GameSession | None:
    if code not in GAMES_BY_CODE:
        return None
    game = await get_game(session, code)
    if game is not None and not game.is_active:
        return None

    if code == "daily_challenge":
        if await daily_challenge_done(session, user_id):
            return None
        expr, answer = daily_challenge_problem(today_local())
        state = {"expr": expr, "answer": answer}
        row = await _ensure_row(session, user_id, "daily_challenge", today_local())
        row.progress = 1  # bitta urinish
    elif code == "quiz":
        state = build_quiz(_rng)
    elif code == "truefalse":
        state = build_true_false(_rng)
    elif code.startswith("math_"):
        expr, answer = generate_math(code.split("_", 1)[1], _rng)
        state = {"expr": expr, "answer": answer}
    elif code == "word":
        word = pick_word(lang, _rng)
        state = {"word": word, "scrambled": scramble_word(word, _rng), "lang": lang}
    elif code == "riddle":
        state = {"r": _rng.randrange(len(RIDDLES)), "lang": lang}
    elif code == "guess":
        state = {"secret": _rng.randint(1, 100), "attempts": 0, "max": GUESS_MAX_ATTEMPTS}
    else:  # pragma: no cover
        return None

    await _expire_active(session, user_id)
    gs = GameSession(user_id=user_id, game_code=code, status="active", state=state)
    session.add(gs)
    await session.flush()
    return gs


async def get_session(session: AsyncSession, user_id: int, session_id: int) -> GameSession | None:
    await session.flush()
    gs = (
        await session.execute(
            select(GameSession)
            .where(GameSession.id == session_id, GameSession.user_id == user_id)
            .execution_options(populate_existing=True)
        )
    ).scalar_one_or_none()
    return gs


def _time_limit(code: str) -> int:
    return GAMES_BY_CODE.get(code, {}).get("time_limit", 60)


async def answer(session: AsyncSession, user_id: int, session_id: int, value: str) -> GameOutcome:
    gs = await get_session(session, user_id, session_id)
    if gs is None or gs.status != "active":
        return GameOutcome(status="invalid", session=gs)

    started = as_aware(gs.started_at) or now_utc()
    if now_utc() - started > timedelta(seconds=_time_limit(gs.game_code)):
        return await _finish(session, gs, won=False, status_override="expired")

    state = dict(gs.state or {})
    code = gs.game_code

    if code in ("quiz",):
        won = value.isdigit() and int(value) == state["answer"]
    elif code == "truefalse":
        won = (value == "1") == bool(state["answer"])
    elif code.startswith("math_") or code == "daily_challenge":
        cleaned = value.strip().replace(" ", "")
        won = cleaned.lstrip("-").isdigit() and int(cleaned) == int(state["answer"])
    elif code == "word":
        won = normalize_answer(value) == normalize_answer(state["word"])
    elif code == "riddle":
        won = check_riddle(value, int(state["r"]), state.get("lang", "uz"))
    elif code == "guess":
        cleaned = value.strip()
        if not cleaned.isdigit() or not 1 <= int(cleaned) <= 100:
            return GameOutcome(status="continue", session=gs, hint="range")
        state["attempts"] = int(state.get("attempts", 0)) + 1
        feedback = guess_feedback(int(state["secret"]), int(cleaned))
        gs.state = state  # JSON ustunini yangilash uchun yangi obyekt beriladi
        await session.flush()
        if feedback == "correct":
            return await _finish(session, gs, won=True)
        if state["attempts"] >= int(state.get("max", GUESS_MAX_ATTEMPTS)):
            return await _finish(session, gs, won=False)
        return GameOutcome(status="continue", session=gs, hint=feedback)
    else:  # pragma: no cover
        return GameOutcome(status="invalid", session=gs)

    return await _finish(session, gs, won=won)


async def give_up(session: AsyncSession, user_id: int, session_id: int) -> GameOutcome:
    gs = await get_session(session, user_id, session_id)
    if gs is None or gs.status != "active":
        return GameOutcome(status="invalid", session=gs)
    return await _finish(session, gs, won=False)


async def _finish(session: AsyncSession, gs: GameSession, won: bool, status_override: str | None = None) -> GameOutcome:
    # Atomar yakunlash: bir sessiya ikki marta mukofot bermaydi
    new_status = status_override or ("won" if won else "lost")
    marked = await session.execute(
        update(GameSession)
        .where(GameSession.id == gs.id, GameSession.status == "active")
        .values(status=new_status, finished_at=now_utc())
        .returning(GameSession.id)
        .execution_options(synchronize_session=False)
    )
    if marked.scalar_one_or_none() is None:
        return GameOutcome(status="invalid", session=gs)
    gs.status = new_status

    user_id = gs.user_id
    stats = await get_stats(session, user_id)
    stats.games_played += 1
    stats.games_today += 1
    if won:
        stats.games_won += 1
        if gs.game_code in ("quiz", "truefalse"):
            stats.quiz_correct += 1
    await session.flush()

    outcome = GameOutcome(status=new_status, session=gs)
    await add_mission_progress(session, user_id, "play_games")

    if won:
        game = await get_game(session, gs.game_code)
        cfg = GAMES_BY_CODE[gs.game_code]
        xp_reward = game.xp_reward if game else cfg["xp"]
        coin_reward = game.coin_reward if game else cfg["coins"]
        limit = await settings_service.get_int(session, "game_daily_coin_limit")
        if stats.games_today > limit and gs.game_code != "daily_challenge":
            coin_reward = 0
            outcome.coin_limit_reached = True
        if coin_reward:
            await economy_service.change_balance(session, user_id, coin_reward, "game", f"Game: {gs.game_code}")
        outcome.xp = await economy_service.add_xp(session, user_id, xp_reward)
        outcome.coins = coin_reward
        await session.execute(
            update(GameSession)
            .where(GameSession.id == gs.id)
            .values(xp_earned=outcome.xp.gained, coins_earned=coin_reward)
            .execution_options(synchronize_session=False)
        )
        await add_mission_progress(session, user_id, "win_games")
    else:
        # Mag'lubiyatda ham ishtirok uchun ozgina XP
        outcome.xp = await economy_service.add_xp(session, user_id, 2)

    outcome.referral = await referral_service.try_activate(session, user_id)
    outcome.achievements = await achievement_service.check_and_award(session, user_id)
    return outcome
