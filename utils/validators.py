"""Kiruvchi ma'lumotlarni tekshirish."""
from __future__ import annotations

import re
from datetime import date, datetime

MAX_AI_INPUT = 3500
MAX_TOOL_INPUT = 1500
MAX_QR_INPUT = 1000

_DATE_RE = re.compile(r"^\s*(\d{1,2})[./-](\d{1,2})[./-](\d{4})\s*$")
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def clean_text(text: str | None, max_len: int) -> str | None:
    """Boshqaruv belgilarini olib tashlaydi, uzunlikni tekshiradi."""
    if text is None:
        return None
    text = _CONTROL_RE.sub("", text).strip()
    if not text or len(text) > max_len:
        return None
    return text


def parse_int(text: str | None, min_value: int | None = None, max_value: int | None = None) -> int | None:
    if text is None:
        return None
    text = text.strip().replace(" ", "")
    if not re.fullmatch(r"-?\d{1,15}", text):
        return None
    value = int(text)
    if min_value is not None and value < min_value:
        return None
    if max_value is not None and value > max_value:
        return None
    return value


def parse_date(text: str | None) -> date | None:
    """'25.12.2026' ko'rinishidagi sanani o'qiydi."""
    if not text:
        return None
    match = _DATE_RE.match(text)
    if not match:
        return None
    day, month, year = (int(g) for g in match.groups())
    try:
        return datetime(year, month, day).date()
    except ValueError:
        return None


def parse_range(text: str | None) -> tuple[int, int] | None:
    """'1 100' yoki '1-100' -> (1, 100)"""
    if not text:
        return None
    match = re.fullmatch(r"\s*(-?\d{1,12})\s*(?:-|\s|,|\.\.)\s*(-?\d{1,12})\s*", text)
    if not match:
        return None
    low, high = int(match.group(1)), int(match.group(2))
    if low > high:
        low, high = high, low
    if high - low > 10**12:
        return None
    return low, high


def parse_ref_payload(payload: str | None) -> int | None:
    """/start ref_123456 -> 123456"""
    if not payload:
        return None
    match = re.fullmatch(r"ref_(\d{3,15})", payload.strip())
    return int(match.group(1)) if match else None
