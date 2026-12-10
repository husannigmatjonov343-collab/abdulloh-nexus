"""Handlerlar uchun umumiy yordamchilar."""
from __future__ import annotations

import logging

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from locales import t
from services.achievement_service import Unlocked
from services.economy_service import XpResult

logger = logging.getLogger(__name__)


async def show(event: Message | CallbackQuery, text: str, markup: InlineKeyboardMarkup | None = None) -> None:
    """Callback bo'lsa — xabarni tahrirlaydi, aks holda yangi xabar yuboradi."""
    if isinstance(event, CallbackQuery):
        message = event.message
        if isinstance(message, Message) and (message.text is not None):
            try:
                await message.edit_text(text, reply_markup=markup)
                return
            except TelegramBadRequest as exc:
                if "message is not modified" in str(exc):
                    return
                logger.debug("edit_text ishlamadi: %s", exc)
        if isinstance(message, Message):
            await message.answer(text, reply_markup=markup)
        else:
            await event.bot.send_message(event.from_user.id, text, reply_markup=markup)  # type: ignore[union-attr]
        return
    await event.answer(text, reply_markup=markup)


async def safe_answer(callback: CallbackQuery, text: str | None = None, alert: bool = False) -> None:
    try:
        await callback.answer(text, show_alert=alert)
    except TelegramBadRequest:
        pass  # eski callback (query is too old)


def reward_lines(lang: str, xp: XpResult | None = None, coins: int = 0,
                 achievements: list[Unlocked] | None = None) -> str:
    """Mukofotlar haqida standart matn bloki."""
    lines: list[str] = []
    if coins:
        lines.append(t(lang, "reward_coins", coins=coins))
    if xp and xp.gained:
        lines.append(t(lang, "reward_xp", xp=xp.gained) + (" ⚡x2" if xp.boosted else ""))
    if xp and xp.leveled_up:
        lines.append(t(lang, "level_up", level=xp.level, bonus=xp.level_bonus))
    for ach in achievements or []:
        lines.append(t(lang, "achievement_unlocked", icon=ach.icon, name=t(lang, f"ach_{ach.code}")))
    return "\n".join(lines)


def total_pages(total: int, per_page: int) -> int:
    return max(1, (total + per_page - 1) // per_page)


def clamp_page(page: int, pages: int) -> int:
    return max(0, min(page, pages - 1))
