"""⚙️ SETTINGS"""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import User
from handlers.common import safe_answer, show
from keyboards.callbacks import Nav, SetCB
from keyboards.inline import language_kb, settings_menu
from keyboards.main import main_menu, only_nav
from locales import LANGUAGE_LABELS, LANGUAGES, t
from utils.helpers import esc

router = Router(name="settings")


@router.callback_query(Nav.filter(F.to == "settings"))
async def settings_home(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.clear()
    await show(callback, t(lang, "settings_menu", language=LANGUAGE_LABELS[lang]), settings_menu(lang))
    await safe_answer(callback)


@router.callback_query(SetCB.filter(F.action == "lang"))
async def choose_language(callback: CallbackQuery, lang: str) -> None:
    await show(callback, t(lang, "choose_language"), language_kb(lang))
    await safe_answer(callback)


@router.message(Command("lang"))
async def cmd_lang(message: Message, lang: str) -> None:
    await message.answer(t(lang, "choose_language"), reply_markup=language_kb(lang))


@router.callback_query(SetCB.filter(F.action == "setlang"))
async def set_language(callback: CallbackQuery, callback_data: SetCB, session: AsyncSession,
                       user: User, is_admin: bool) -> None:
    new_lang = callback_data.value
    if new_lang not in LANGUAGES:
        await safe_answer(callback, t(user.language, "error_generic"), alert=True)
        return
    user.language = new_lang
    await session.commit()
    text = t(new_lang, "language_changed") + "\n\n" + t(new_lang, "main_menu", name=esc(user.first_name or "NEXUS"))
    await show(callback, text, main_menu(new_lang, is_admin))
    await safe_answer(callback, "✅")


@router.callback_query(SetCB.filter(F.action == "help"))
async def help_view(callback: CallbackQuery, lang: str) -> None:
    await show(callback, t(lang, "help"), only_nav(lang, "settings"))
    await safe_answer(callback)
