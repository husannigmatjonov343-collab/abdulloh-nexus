"""/start, bosh menyu, yordam, bot haqida, /cancel."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database.models import User
from handlers.common import safe_answer, show
from keyboards.callbacks import Nav
from keyboards.inline import language_kb
from keyboards.main import main_menu, only_nav
from locales import t
from services import referral_service
from utils.helpers import esc
from utils.validators import parse_ref_payload

router = Router(name="start")

BOT_VERSION = "1.0.0"


def menu_text(lang: str, user: User) -> str:
    return t(lang, "main_menu", name=esc(user.first_name or user.username or "NEXUS"))


@router.message(CommandStart())
async def cmd_start(message: Message, command: CommandObject, state: FSMContext, session: AsyncSession,
                    user: User, lang: str, is_new: bool, is_admin: bool) -> None:
    await state.clear()
    referrer_id = parse_ref_payload(command.args)
    if is_new and referrer_id:
        if await referral_service.register_referral(session, user.id, referrer_id):
            await message.answer(t(lang, "referral_registered"))
    await session.commit()

    await message.answer(t(lang, "welcome"))
    if is_new:
        await message.answer(t(lang, "choose_language"), reply_markup=language_kb(lang, back_to=None))
    await message.answer(menu_text(lang, user), reply_markup=main_menu(lang, is_admin))


@router.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext, user: User, lang: str, is_admin: bool) -> None:
    await state.clear()
    await message.answer(menu_text(lang, user), reply_markup=main_menu(lang, is_admin))


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext, user: User, lang: str, is_admin: bool) -> None:
    await state.clear()
    await message.answer(t(lang, "cancelled"), reply_markup=main_menu(lang, is_admin))


@router.message(Command("help"))
async def cmd_help(message: Message, lang: str) -> None:
    await message.answer(t(lang, "help"), reply_markup=only_nav(lang))


@router.callback_query(Nav.filter(F.to == "home"))
async def nav_home(callback: CallbackQuery, state: FSMContext, user: User, lang: str, is_admin: bool) -> None:
    await state.clear()
    await show(callback, menu_text(lang, user), main_menu(lang, is_admin))
    await safe_answer(callback)


@router.callback_query(Nav.filter(F.to == "about"))
async def nav_about(callback: CallbackQuery, lang: str) -> None:
    ai_status = t(lang, "ai_on") if settings.ai_enabled else t(lang, "ai_off")
    await show(callback, t(lang, "about", version=BOT_VERSION, ai_status=ai_status), only_nav(lang))
    await safe_answer(callback)
