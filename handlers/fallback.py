"""Hech bir handler ushlamagan xabar va tugmalar (eng oxirida ulanadi)."""
from __future__ import annotations

from aiogram import Router
from aiogram.types import CallbackQuery, Message

from database.models import User
from handlers.common import safe_answer
from keyboards.main import main_menu
from locales import t

router = Router(name="fallback")


@router.message()
async def unknown_message(message: Message, user: User, lang: str, is_admin: bool) -> None:
    if message.text and message.text.startswith("/"):
        await message.answer(t(lang, "unknown_command"), reply_markup=main_menu(lang, is_admin))
        return
    await message.answer(t(lang, "use_menu"), reply_markup=main_menu(lang, is_admin))


@router.callback_query()
async def unknown_callback(callback: CallbackQuery, lang: str) -> None:
    await safe_answer(callback, t(lang, "button_outdated"), alert=True)
