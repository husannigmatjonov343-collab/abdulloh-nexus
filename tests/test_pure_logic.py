"""Sof mantiq testlari (DB va Telegram talab qilinmaydi)."""
import logging
import random
from datetime import date

import pytest

from data.content import QUIZ, RIDDLES
from services.game_logic import (
    build_quiz,
    check_riddle,
    daily_challenge_problem,
    generate_math,
    guess_feedback,
    normalize_answer,
    rps_result,
    scramble_word,
)
from services.levels import level_from_xp, level_progress, xp_for_level
from utils.calculator import CalcError, calculate
from utils.converter import ConvertError, convert, parse_and_convert
from utils.logging_config import SecretFilter
from utils.text_tools import cyrillic_to_latin, generate_password, latin_to_cyrillic, text_stats
from utils.validators import clean_text, parse_date, parse_int, parse_range, parse_ref_payload


# ------------------------------------------------------------------ kalkulyator
@pytest.mark.parametrize("expr,expected", [
    ("2+2*3", "8"), ("(15-3)/4", "3"), ("2^10", "1024"), ("sqrt(144)", "12"),
    ("15%4", "3"), ("10/4", "2.5"), ("-5+3", "-2"), ("factorial(5)", "120"), ("2,5*2", "5"),
])
def test_calculator(expr, expected):
    assert calculate(expr) == expected


@pytest.mark.parametrize("expr", ["__import__('os')", "1/0", "2**100000", "open('x')", "a+b", "", "x" * 300])
def test_calculator_rejects(expr):
    with pytest.raises(CalcError):
        calculate(expr)


def test_calculator_trig_degrees():
    assert calculate("sin(30)") == "0.5"


# ------------------------------------------------------------------ konvertor
def test_converter():
    assert convert("length", 1, "km", "m") == 1000
    assert round(convert("temperature", 100, "c", "f"), 6) == 212
    assert round(convert("temperature", 0, "c", "k"), 2) == 273.15
    assert convert("data", 1, "gb", "mb") == 1024
    value, src, result, dst = parse_and_convert("area", "1 ha to sotix")
    assert (value, src, result, dst) == (1.0, "ha", 100.0, "sotix")


def test_converter_errors():
    with pytest.raises(ConvertError):
        parse_and_convert("length", "abc")
    with pytest.raises(ConvertError):
        convert("length", 1, "kg", "m")


# ------------------------------------------------------------------ darajalar
def test_levels():
    assert level_from_xp(0) == 1
    assert level_from_xp(99) == 1
    assert level_from_xp(100) == 2
    assert level_from_xp(299) == 2
    assert level_from_xp(300) == 3
    for lvl in range(1, 60):
        assert level_from_xp(xp_for_level(lvl)) == lvl
        assert level_from_xp(xp_for_level(lvl + 1) - 1) == lvl
    level, cur, need = level_progress(150)
    assert (level, cur, need) == (2, 50, 200)


# ------------------------------------------------------------------ o'yin mantiqi
def test_math_generation_is_correct():
    rng = random.Random(42)
    for difficulty in ("easy", "medium", "hard"):
        for _ in range(200):
            expr, answer = generate_math(difficulty, rng)
            py = expr.replace("×", "*").replace("÷", "//").replace("²", "**2")
            assert eval(py) == answer, expr  # noqa: S307 — faqat test ichida, o'zimiz yaratgan ifoda
            assert isinstance(answer, int)


def test_daily_challenge_deterministic():
    d = date(2026, 12, 1)
    assert daily_challenge_problem(d) == daily_challenge_problem(d)
    expr, answer = daily_challenge_problem(d)
    assert eval(expr.replace("×", "*").replace("÷", "//")) == answer  # noqa: S307


def test_quiz_shuffle_keeps_correct_answer():
    rng = random.Random(1)
    for _ in range(100):
        state = build_quiz(rng)
        q = QUIZ[state["q"]]
        assert state["order"][state["answer"]] == q["answer"]
        assert sorted(state["order"]) == list(range(len(q["options"])))


def test_quiz_bank_valid():
    for q in QUIZ:
        assert len(q["options"]) == 4
        assert 0 <= q["answer"] < 4


def test_riddles():
    idx = next(i for i, r in enumerate(RIDDLES) if "soat" in r["a"]["uz"])
    assert check_riddle("Soat", idx, "uz")
    assert check_riddle("bu soat!", idx, "uz")
    assert check_riddle("часы", idx, "ru")
    assert check_riddle("a clock", idx, "en")
    assert not check_riddle("mashina", idx, "uz")
    assert not check_riddle("", idx, "uz")


def test_scramble_and_normalize():
    rng = random.Random(3)
    scrambled = scramble_word("kompyuter", rng)
    assert sorted(scrambled.replace(" ", "").lower()) == sorted("kompyuter")
    assert normalize_answer("  O‘zbekiston!! ") == "o'zbekiston"


def test_rps_and_guess():
    assert rps_result("rock", "scissors") == "win"
    assert rps_result("rock", "paper") == "lose"
    assert rps_result("paper", "paper") == "draw"
    assert guess_feedback(50, 30) == "higher"
    assert guess_feedback(50, 70) == "lower"
    assert guess_feedback(50, 50) == "correct"


# ------------------------------------------------------------------ validatorlar
def test_validators():
    assert parse_int("42") == 42
    assert parse_int("1 000") == 1000
    assert parse_int("abc") is None
    assert parse_int("5", 10) is None
    assert parse_date("31.12.2026") == date(2026, 12, 31)
    assert parse_date("31.02.2026") is None
    assert parse_range("1 100") == (1, 100)
    assert parse_range("100-1") == (1, 100)
    assert parse_range("x") is None
    assert parse_ref_payload("ref_123456789") == 123456789
    assert parse_ref_payload("ref_abc") is None
    assert parse_ref_payload(None) is None
    assert clean_text("  salom\x00  ", 100) == "salom"
    assert clean_text("x" * 101, 100) is None


# ------------------------------------------------------------------ matn vositalari
def test_transliteration():
    assert latin_to_cyrillic("salom dunyo") == "салом дунё"
    assert latin_to_cyrillic("o'zbek") == "ўзбек"
    assert cyrillic_to_latin("Ўзбекистон") == "O'zbekiston"


def test_text_stats():
    s = text_stats("Salom dunyo. Qalaysan?")
    assert s["words"] == 3 and s["sentences"] == 2


def test_password_generator():
    for length in (8, 16, 32):
        pwd = generate_password(length)
        assert len(pwd) == length
        assert any(c.isdigit() for c in pwd) and any(c.isupper() for c in pwd) and any(c.islower() for c in pwd)
    assert len({generate_password(16) for _ in range(50)}) == 50


# ------------------------------------------------------------------ xavfsiz logging
def test_secret_filter_redacts_token():
    token = "1234567890:ABCdefGHIjklMNOpqrSTUvwxYZ0123456789"
    record = logging.LogRecord("x", logging.INFO, "f", 1, f"url https://api.telegram.org/bot{token}/getMe", None, None)
    SecretFilter().filter(record)
    assert token not in record.getMessage()
    record = logging.LogRecord("x", logging.INFO, "f", 1, "postgresql+asyncpg://nexus:SuperSecret@db/x", None, None)
    SecretFilter().filter(record)
    assert "SuperSecret" not in record.getMessage()


# ------------------------------------------------------------------ DATABASE_URL
def test_normalize_database_url():
    from utils.db_url import normalize_database_url as n

    neon = "postgresql://u:p@ep-x.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
    assert n(neon) == "postgresql+asyncpg://u:p@ep-x.aws.neon.tech/neondb?ssl=require"
    assert n("postgres://u:p@h:5432/db") == "postgresql+asyncpg://u:p@h:5432/db"
    assert n("postgresql+asyncpg://u:p@h/db") == "postgresql+asyncpg://u:p@h/db"
    assert n("sqlite+aiosqlite:///./nexus.db") == "sqlite+aiosqlite:///./nexus.db"
    assert n("postgresql://u:p@h/db?sslmode=disable") == "postgresql+asyncpg://u:p@h/db"
