"""Matn vositalari va parol generatori (sof funksiyalar)."""
from __future__ import annotations

import secrets
import string

_LAT2CYR_MULTI = [
    ("o'", "ў"), ("g'", "ғ"), ("O'", "Ў"), ("G'", "Ғ"),
    ("oʻ", "ў"), ("gʻ", "ғ"), ("Oʻ", "Ў"), ("Gʻ", "Ғ"),
    ("sh", "ш"), ("ch", "ч"), ("Sh", "Ш"), ("Ch", "Ч"), ("SH", "Ш"), ("CH", "Ч"),
    ("yo", "ё"), ("yu", "ю"), ("ya", "я"), ("Yo", "Ё"), ("Yu", "Ю"), ("Ya", "Я"),
    ("ng", "нг"),
]
_LAT2CYR = dict(zip(  # noqa: B905 — uzunliklar teng (testlangan)
    "abdefghijklmnopqrstuvxyzABDEFGHIJKLMNOPQRSTUVXYZ'",
    "абдефгҳижклмнопқрстувхйзАБДЕФГҲИЖКЛМНОПҚРСТУВХЙЗъ",
))
_CYR2LAT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo", "ж": "j", "з": "z",
    "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
    "с": "s", "т": "t", "у": "u", "ф": "f", "х": "x", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sh",
    "ъ": "'", "ы": "i", "ь": "", "э": "e", "ю": "yu", "я": "ya", "ў": "o'", "қ": "q", "ғ": "g'",
    "ҳ": "h",
}


def latin_to_cyrillic(text: str) -> str:
    for src, dst in _LAT2CYR_MULTI:
        text = text.replace(src, dst)
    result = []
    for ch in text:
        result.append(_LAT2CYR.get(ch, ch))
    out = "".join(result)
    # o'zbek kirillida "e" so'z boshida "э"
    words = out.split(" ")
    words = [("Э" + w[1:]) if w.startswith("Е") else (("э" + w[1:]) if w.startswith("е") else w) for w in words]
    return " ".join(words)


def cyrillic_to_latin(text: str) -> str:
    result = []
    for ch in text:
        low = ch.lower()
        if low in _CYR2LAT:
            rep = _CYR2LAT[low]
            if ch != low and rep:
                rep = rep[0].upper() + rep[1:]
            result.append(rep)
        else:
            result.append(ch)
    return "".join(result)


def text_stats(text: str) -> dict[str, int]:
    words = text.split()
    sentences = sum(text.count(p) for p in ".!?") or (1 if text.strip() else 0)
    return {
        "chars": len(text),
        "chars_no_spaces": len(text.replace(" ", "").replace("\n", "")),
        "words": len(words),
        "lines": text.count("\n") + 1 if text else 0,
        "sentences": sentences,
    }


def transform_text(op: str, text: str) -> str:
    if op == "upper":
        return text.upper()
    if op == "lower":
        return text.lower()
    if op == "title":
        return text.title()
    if op == "reverse":
        return text[::-1]
    if op == "lat2cyr":
        return latin_to_cyrillic(text)
    if op == "cyr2lat":
        return cyrillic_to_latin(text)
    if op == "nospace":
        return " ".join(text.split())
    raise ValueError(op)


def generate_password(length: int = 16, symbols: bool = True) -> str:
    """Kriptografik xavfsiz parol: har bir belgi turi kamida bir marta."""
    length = max(8, min(64, length))
    pools = [string.ascii_lowercase, string.ascii_uppercase, string.digits]
    if symbols:
        pools.append("!@#$%^&*-_=+?")
    alphabet = "".join(pools)
    while True:
        password = [secrets.choice(pool) for pool in pools]
        password += [secrets.choice(alphabet) for _ in range(length - len(pools))]
        secrets.SystemRandom().shuffle(password)
        result = "".join(password)
        if all(any(c in pool for c in result) for pool in pools):
            return result
