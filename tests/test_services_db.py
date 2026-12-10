"""Iqtisod, kunlik mukofot, o'yin va referal servislarining integratsion testlari (SQLite xotirada)."""
import pytest

pytest.importorskip("sqlalchemy")
pytest.importorskip("aiosqlite")
pytest.importorskip("pytest_asyncio")
pytest.importorskip("aiogram")

import pytest_asyncio  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker  # noqa: E402

from database.database import build_engine  # noqa: E402

from database.models import Base  # noqa: E402
from database.repositories import get_or_create_user, get_stats, get_wallet, seed_reference_data  # noqa: E402
from services import economy_service, game_service, referral_service, reward_service  # noqa: E402
from services.economy_service import InsufficientFunds  # noqa: E402


@pytest_asyncio.fixture
async def session(tmp_path):
    engine = build_engine(f"sqlite+aiosqlite:///{tmp_path}/test.db", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    maker = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)
    async with maker() as s:
        await seed_reference_data(s)
        yield s
    await engine.dispose()


async def _user(session: AsyncSession, uid: int = 1001):
    user, created = await get_or_create_user(session, uid, "tester", "Test", "uz")
    await session.commit()
    return user


async def test_registration_idempotent(session):
    user = await _user(session)
    again, created = await get_or_create_user(session, user.id, "tester", "Test", "uz")
    assert not created and again.id == user.id


async def test_balance_changes_atomic(session):
    user = await _user(session)
    assert await economy_service.change_balance(session, user.id, 100, "admin") == 100
    assert await economy_service.change_balance(session, user.id, -40, "admin") == 60
    with pytest.raises(InsufficientFunds):
        await economy_service.change_balance(session, user.id, -61, "admin")
    wallet = await get_wallet(session, user.id)
    assert wallet.balance == 60 and wallet.total_earned == 100 and wallet.total_spent == 40


async def test_level_up_bonus(session):
    user = await _user(session)
    result = await economy_service.add_xp(session, user.id, 300)
    assert result.leveled_up and result.level == 3
    wallet = await get_wallet(session, user.id)
    assert wallet.balance == 20 * 2 + 20 * 3  # 2- va 3-daraja bonuslari


async def test_daily_reward_once_per_day(session):
    user = await _user(session)
    first = await reward_service.claim_daily(session, user.id)
    await session.commit()
    assert first.ok and first.streak == 1 and first.coins > 0
    second = await reward_service.claim_daily(session, user.id)
    assert not second.ok and second.already


async def test_quiz_win_gives_rewards(session):
    user = await _user(session)
    gs = await game_service.start_game(session, user.id, "quiz", "uz")
    await session.commit()
    outcome = await game_service.answer(session, user.id, gs.id, str(gs.state["answer"]))
    await session.commit()
    assert outcome.status == "won" and outcome.coins > 0 and outcome.xp.gained > 0
    # Qayta javob berish mukofot bermaydi
    again = await game_service.answer(session, user.id, gs.id, str(gs.state["answer"]))
    assert again.status == "invalid"
    stats = await get_stats(session, user.id)
    assert stats.games_played == 1 and stats.games_won == 1


async def test_purchase_and_badge(session):
    user = await _user(session)
    no_money = await economy_service.purchase(session, user.id, "badge_star")
    assert not no_money.ok and no_money.reason == "no_money"
    await economy_service.change_balance(session, user.id, 1000, "admin")
    bought = await economy_service.purchase(session, user.id, "badge_star")
    assert bought.ok and bought.balance == 700
    owned = await economy_service.purchase(session, user.id, "badge_star")
    assert not owned.ok and owned.reason == "owned"
    assert await economy_service.equip_badge(session, user, "badge_star")
    assert user.badge == "🌟"


async def test_referral_flow(session):
    referrer = await _user(session, 2001)
    newbie = await _user(session, 2002)
    assert not await referral_service.register_referral(session, referrer.id, referrer.id)  # o'zini taklif qila olmaydi
    assert await referral_service.register_referral(session, newbie.id, referrer.id)
    assert not await referral_service.register_referral(session, newbie.id, referrer.id)  # ikkinchi marta yo'q
    await session.commit()
    # O'yin o'ynamaguncha mukofot yo'q
    assert await referral_service.try_activate(session, newbie.id) is None
    gs = await game_service.start_game(session, newbie.id, "quiz", "uz")
    outcome = await game_service.answer(session, newbie.id, gs.id, str(gs.state["answer"]))
    await session.commit()
    assert outcome.referral is not None and outcome.referral.referrer_id == referrer.id
    assert await referral_service.try_activate(session, newbie.id) is None  # faqat bir marta


async def test_missions(session):
    user = await _user(session)
    await reward_service.add_mission_progress(session, user.id, "use_tools")
    status, xp, coins = await reward_service.claim_mission(session, user.id, "use_tools")
    assert status == "ok" and coins > 0
    status, _, _ = await reward_service.claim_mission(session, user.id, "use_tools")
    assert status == "claimed"
    status, _, _ = await reward_service.claim_mission(session, user.id, "play_games")
    assert status == "not_done"
