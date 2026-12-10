"""O'yinlarning sof mantiqi (DB va Telegram'ga bog'liq emas — testlanadi)."""
from __future__ import annotations

import random
import re
import unicodedata
from datetime import date

from data.content import QUIZ, RIDDLES, TRUE_FALSE, WORDS

DIFFICULTIES = ("easy", "medium", "hard")


def normalize_answer(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "").lower().strip()
    text = text.replace("ʻ", "'").replace("’", "'").replace("‘", "'").replace("`", "'").replace("ё", "е")
    text = re.sub(r"[^\w\s']", " ", text)
    return " ".join(text.split())


def generate_math(difficulty: str, rng: random.Random | None = None) -> tuple[str, int]:
    """(ifoda, javob) qaytaradi. Javob har doim butun son."""
    rng = rng or random.Random()
    if difficulty == "easy":
        a, b = rng.randint(2, 50), rng.randint(2, 50)
        op = rng.choice(["+", "-"])
        if op == "-" and b > a:
            a, b = b, a
        return f"{a} {op} {b}", a + b if op == "+" else a - b
    if difficulty == "medium":
        kind = rng.choice(["mul", "div", "mix"])
        if kind == "mul":
            a, b = rng.randint(3, 15), rng.randint(3, 15)
            return f"{a} × {b}", a * b
        if kind == "div":
            b, result = rng.randint(2, 12), rng.randint(2, 15)
            return f"{b * result} ÷ {b}", result
        a, b, c = rng.randint(2, 12), rng.randint(2, 12), rng.randint(1, 40)
        return f"{a} × {b} + {c}", a * b + c
    # hard
    kind = rng.choice(["three", "square", "paren"])
    if kind == "three":
        a, b, c, d = rng.randint(10, 30), rng.randint(3, 12), rng.randint(10, 99), rng.randint(5, 50)
        return f"{a} × {b} + {c} - {d}", a * b + c - d
    if kind == "square":
        a, b = rng.randint(11, 25), rng.randint(2, 30)
        return f"{a}² - {b}", a * a - b
    a, b, c = rng.randint(5, 30), rng.randint(5, 30), rng.randint(3, 12)
    return f"({a} + {b}) × {c}", (a + b) * c


def daily_challenge_problem(day: date) -> tuple[str, int]:
    """Har kuni hamma uchun bir xil, sanaga bog'liq masala."""
    rng = random.Random(day.toordinal() * 7919)
    a, b, c, d = rng.randint(12, 40), rng.randint(6, 19), rng.randint(50, 300), rng.randint(2, 9)
    # bo'linish butun chiqishi uchun c ni moslaymiz
    c = c - (c % d)
    expression = f"{a} × {b} + {c} ÷ {d}"
    return expression, a * b + c // d


def scramble_word(word: str, rng: random.Random | None = None) -> str:
    rng = rng or random.Random()
    letters = list(word)
    for _ in range(10):
        rng.shuffle(letters)
        if "".join(letters) != word:
            break
    return " ".join(letters).upper()


def pick_word(lang: str, rng: random.Random | None = None) -> str:
    rng = rng or random.Random()
    return rng.choice(WORDS.get(lang) or WORDS["uz"])


def check_riddle(answer: str, riddle_index: int, lang: str) -> bool:
    accepted = RIDDLES[riddle_index]["a"]
    variants = accepted.get(lang, []) + accepted.get("uz", [])
    norm = normalize_answer(answer)
    if not norm:
        return False
    words = set(norm.split())
    for variant in variants:
        v = normalize_answer(variant)
        if norm == v or v in words or (len(v.split()) > 1 and v in norm):
            return True
    return False


def build_quiz(rng: random.Random | None = None, exclude: list[int] | None = None) -> dict:
    """Savol tanlaydi va variantlarni aralashtiradi."""
    rng = rng or random.Random()
    pool = [i for i in range(len(QUIZ)) if i not in (exclude or [])] or list(range(len(QUIZ)))
    index = rng.choice(pool)
    order = list(range(len(QUIZ[index]["options"])))
    rng.shuffle(order)
    correct_position = order.index(QUIZ[index]["answer"])
    return {"q": index, "order": order, "answer": correct_position}


def build_true_false(rng: random.Random | None = None) -> dict:
    rng = rng or random.Random()
    index = rng.randrange(len(TRUE_FALSE))
    return {"s": index, "answer": TRUE_FALSE[index]["a"]}


RPS_BEATS = {"rock": "scissors", "scissors": "paper", "paper": "rock"}


def rps_result(player: str, bot: str) -> str:
    """'win' | 'lose' | 'draw'"""
    if player not in RPS_BEATS or bot not in RPS_BEATS:
        raise ValueError("bad move")
    if player == bot:
        return "draw"
    return "win" if RPS_BEATS[player] == bot else "lose"


def guess_feedback(secret: int, guess: int) -> str:
    if guess == secret:
        return "correct"
    return "higher" if guess < secret else "lower"
