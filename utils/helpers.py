"""Umumiy yordamchi funksiyalar (aiogram'ga bog'liq emas)."""
from __future__ import annotations

import html
import re
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from config import settings

TZ = ZoneInfo(settings.timezone)


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def now_local() -> datetime:
    return datetime.now(TZ)


def today_local() -> date:
    return now_local().date()


def local_day_start_utc(day: date | None = None) -> datetime:
    """Mahalliy kun boshining UTC vaqti (kunlik statistikalar uchun)."""
    day = day or today_local()
    return datetime(day.year, day.month, day.day, tzinfo=TZ).astimezone(timezone.utc)


def as_aware(dt: datetime | None) -> datetime | None:
    """SQLite naive datetime qaytaradi — UTC deb hisoblaymiz."""
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def fmt_date(dt: datetime | date | None) -> str:
    if dt is None:
        return "—"
    if isinstance(dt, datetime):
        dt = as_aware(dt).astimezone(TZ)  # type: ignore[union-attr]
        return dt.strftime("%d.%m.%Y %H:%M")
    return dt.strftime("%d.%m.%Y")


def fmt_num(value: int | float) -> str:
    """1234567 -> '1 234 567'"""
    if isinstance(value, float) and not value.is_integer():
        return f"{value:,.2f}".replace(",", " ")
    return f"{int(value):,}".replace(",", " ")


def esc(value: object) -> str:
    return html.escape(str(value), quote=False)


def progress_bar(current: int, total: int, length: int = 10) -> str:
    if total <= 0:
        return "▰" * length
    filled = max(0, min(length, round(length * current / total)))
    return "▰" * filled + "▱" * (length - filled)


def split_text(text: str, limit: int = 4000) -> list[str]:
    """Telegram 4096 belgi chegarasi uchun matnni bo'laklarga ajratish."""
    if len(text) <= limit:
        return [text]
    parts: list[str] = []
    current = ""
    for line in text.split("\n"):
        while len(line) > limit:
            if current:
                parts.append(current)
                current = ""
            parts.append(line[:limit])
            line = line[limit:]
        if len(current) + len(line) + 1 > limit:
            parts.append(current)
            current = line
        else:
            current = f"{current}\n{line}" if current else line
    if current:
        parts.append(current)
    return parts


def display_name(first_name: str | None, username: str | None, user_id: int) -> str:
    if first_name:
        return first_name[:32]
    if username:
        return "@" + username
    return f"NEXUS-{user_id}"


def yesterday(day: date) -> date:
    return day - timedelta(days=1)


def medal(rank: int) -> str:
    return {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"{rank}.")


_TAG_RE = re.compile(r"<[^>]+>")


def strip_tags(text: str) -> str:
    """Alert oynalari HTML'ni ko'rsatmaydi — teglarni olib tashlaymiz."""
    return html.unescape(_TAG_RE.sub("", text))
