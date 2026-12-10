"""🛠 TOOLS CENTER"""
from __future__ import annotations

import asyncio
import io
import random
import secrets

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import User
from database.repositories import get_stats
from handlers.common import reward_lines, safe_answer, show
from keyboards.callbacks import Nav, ToolCB
from keyboards.inline import (
    CONVERTER_CATEGORIES,
    DATE_OPS,
    TEXT_OPS,
    converter_categories,
    date_ops,
    password_lengths,
    random_presets,
    text_ops,
    tool_done,
    tools_menu,
)
from locales import t
from services import achievement_service
from services.reward_service import add_mission_progress
from states.states import ToolStates
from utils.calculator import CalcError, calculate
from utils.converter import UNITS, ConvertError, format_number, parse_and_convert
from utils.helpers import esc, fmt_num, now_local, today_local
from utils.text_tools import generate_password, text_stats, transform_text
from utils.validators import MAX_QR_INPUT, MAX_TOOL_INPUT, clean_text, parse_date, parse_range

router = Router(name="tools")
_rng = random.SystemRandom()


async def _track(session: AsyncSession, user_id: int, lang: str) -> str:
    """Vosita ishlatilganini hisoblaydi (statistika, missiya, yutuq).

    Yangi ochilgan yutuqlar haqidagi matnni qaytaradi (bo'lmasa — bo'sh satr).
    """
    stats = await get_stats(session, user_id)
    stats.tools_used += 1
    await add_mission_progress(session, user_id, "use_tools")
    unlocked = await achievement_service.check_and_award(session, user_id)
    await session.commit()
    return ("\n\n" + reward_lines(lang, achievements=unlocked)) if unlocked else ""


@router.callback_query(Nav.filter(F.to == "tools"))
async def tools_home(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.clear()
    await show(callback, t(lang, "tools_menu"), tools_menu(lang))
    await safe_answer(callback)


# ------------------------------------------------------------------ kalkulyator
@router.callback_query(ToolCB.filter(F.action == "calc"))
async def calc_start(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.set_state(ToolStates.calc)
    await show(callback, t(lang, "calc_prompt"), tool_done(lang, "calc"))
    await safe_answer(callback)


@router.message(ToolStates.calc, F.text, ~F.text.startswith("/"))
async def calc_input(message: Message, session: AsyncSession, user: User, lang: str) -> None:
    expr = clean_text(message.text, 200)
    try:
        if expr is None:
            raise CalcError("length")
        result = calculate(expr)
    except CalcError as exc:
        await message.answer(t(lang, "calc_error_" + (exc.args[0] if exc.args[0] in ("zero", "big", "power") else "syntax")))
        return
    ach = await _track(session, user.id, lang)
    await message.answer(t(lang, "calc_result", expr=esc(expr), result=result) + ach,
                         reply_markup=tool_done(lang, "calc"))


# ------------------------------------------------------------------ konvertor
@router.callback_query(ToolCB.filter(F.action == "conv"))
async def conv_start(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.clear()
    await show(callback, t(lang, "conv_choose"), converter_categories(lang))
    await safe_answer(callback)


@router.callback_query(ToolCB.filter(F.action == "convcat"))
async def conv_category(callback: CallbackQuery, callback_data: ToolCB, state: FSMContext, lang: str) -> None:
    category = callback_data.value
    if category not in CONVERTER_CATEGORIES:
        await safe_answer(callback, t(lang, "error_generic"), alert=True)
        return
    await state.set_state(ToolStates.convert)
    await state.update_data(conv_cat=category)
    units = ", ".join(UNITS[category].keys())
    example = {"length": "10 km m", "mass": "5 kg lb", "temperature": "36.6 c f", "speed": "100 km/h m/s",
               "area": "1 ha sotix", "volume": "2 l ml", "data": "1 gb mb", "time": "3 h min"}[category]
    await show(callback, t(lang, "conv_prompt", category=t(lang, f"conv_{category}"), units=units, example=example),
               tool_done(lang, "conv"))
    await safe_answer(callback)


@router.message(ToolStates.convert, F.text, ~F.text.startswith("/"))
async def conv_input(message: Message, state: FSMContext, session: AsyncSession, user: User, lang: str) -> None:
    data = await state.get_data()
    category = data.get("conv_cat", "length")
    try:
        value, src, result, dst = parse_and_convert(category, (message.text or "")[:100])
    except ConvertError:
        await message.answer(t(lang, "conv_error", units=", ".join(UNITS[category].keys())))
        return
    ach = await _track(session, user.id, lang)
    await message.answer(
        t(lang, "conv_result", value=format_number(value), src=src, result=format_number(result), dst=dst)
        + ach,
        reply_markup=tool_done(lang, "convcat", category),
    )


# ------------------------------------------------------------------ matn vositalari
@router.callback_query(ToolCB.filter(F.action == "text"))
async def text_start(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.clear()
    await show(callback, t(lang, "text_choose"), text_ops(lang))
    await safe_answer(callback)


@router.callback_query(ToolCB.filter(F.action == "textop"))
async def text_op(callback: CallbackQuery, callback_data: ToolCB, state: FSMContext, lang: str) -> None:
    if callback_data.value not in TEXT_OPS:
        await safe_answer(callback, t(lang, "error_generic"), alert=True)
        return
    await state.set_state(ToolStates.text)
    await state.update_data(text_op=callback_data.value)
    await show(callback, t(lang, "text_prompt", op=t(lang, "textop_" + callback_data.value)), tool_done(lang, "text"))
    await safe_answer(callback)


@router.message(ToolStates.text, F.text, ~F.text.startswith("/"))
async def text_input(message: Message, state: FSMContext, session: AsyncSession, user: User, lang: str) -> None:
    text = clean_text(message.text, MAX_TOOL_INPUT)
    if text is None:
        await message.answer(t(lang, "text_too_long", max=MAX_TOOL_INPUT))
        return
    op = (await state.get_data()).get("text_op", "upper")
    if op == "count":
        s = text_stats(text)
        result = t(lang, "text_stats", chars=s["chars"], nospace=s["chars_no_spaces"], words=s["words"],
                   lines=s["lines"], sentences=s["sentences"])
        ach = await _track(session, user.id, lang)
        await message.answer(result + ach, reply_markup=tool_done(lang, "textop", op))
        return
    transformed = transform_text(op, text)
    ach = await _track(session, user.id, lang)
    body = "<code>" + esc(transformed) + "</code>"
    if len(body) + len(ach) > 3900:
        # Juda uzun natija — fayl sifatida yuboramiz
        await message.answer_document(
            BufferedInputFile(transformed.encode("utf-8"), filename="nexus_text.txt"),
            caption=t(lang, "text_as_file") + ach,
            reply_markup=tool_done(lang, "textop", op),
        )
        return
    await message.answer(body + ach, reply_markup=tool_done(lang, "textop", op))


# ------------------------------------------------------------------ parol generatori
@router.callback_query(ToolCB.filter(F.action == "pass"))
async def pass_start(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.clear()
    await show(callback, t(lang, "pass_choose"), password_lengths(lang))
    await safe_answer(callback)


@router.callback_query(ToolCB.filter(F.action == "passlen"))
async def pass_generate(callback: CallbackQuery, callback_data: ToolCB, session: AsyncSession, user: User, lang: str) -> None:
    raw = callback_data.value
    simple = raw.endswith("s")
    try:
        length = int(raw.rstrip("s"))
    except ValueError:
        length = 16
    if length not in (8, 12, 16, 24, 32):
        length = 16
    password = generate_password(length, symbols=not simple)
    ach = await _track(session, user.id, lang)
    await show(callback, t(lang, "pass_result", password=esc(password), length=length) + ach,
               tool_done(lang, "passlen", raw))
    await safe_answer(callback)


# ------------------------------------------------------------------ QR kod
@router.callback_query(ToolCB.filter(F.action == "qr"))
async def qr_start(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.set_state(ToolStates.qr)
    await show(callback, t(lang, "qr_prompt", max=MAX_QR_INPUT), tool_done(lang, "qr"))
    await safe_answer(callback)


def _make_qr(data: str) -> bytes:
    import qrcode  # og'ir kutubxona — faqat kerak bo'lganda

    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=3)
    qr.add_data(data)
    qr.make(fit=True)
    image = qr.make_image(fill_color="#2b0a5e", back_color="white")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


@router.message(ToolStates.qr, F.text, ~F.text.startswith("/"))
async def qr_input(message: Message, session: AsyncSession, user: User, lang: str) -> None:
    data = clean_text(message.text, MAX_QR_INPUT)
    if data is None:
        await message.answer(t(lang, "text_too_long", max=MAX_QR_INPUT))
        return
    png = await asyncio.to_thread(_make_qr, data)  # bloklamaslik uchun alohida oqimda
    ach = await _track(session, user.id, lang)
    await message.answer_photo(
        BufferedInputFile(png, filename="nexus_qr.png"),
        caption=t(lang, "qr_done") + ach,
        reply_markup=tool_done(lang, "qr"),
    )


# ------------------------------------------------------------------ tasodifiy son
@router.callback_query(ToolCB.filter(F.action == "rand"))
async def rand_start(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.clear()
    await show(callback, t(lang, "rand_choose"), random_presets(lang))
    await safe_answer(callback)


@router.callback_query(ToolCB.filter(F.action == "randp"))
async def rand_preset(callback: CallbackQuery, callback_data: ToolCB, state: FSMContext,
                      session: AsyncSession, user: User, lang: str) -> None:
    value = callback_data.value
    if value == "custom":
        await state.set_state(ToolStates.random_range)
        await show(callback, t(lang, "rand_custom_prompt"), tool_done(lang, "rand"))
        await safe_answer(callback)
        return
    if value == "dice":
        await safe_answer(callback)
        if isinstance(callback.message, Message):
            await callback.message.answer_dice(emoji="🎲")
            ach = await _track(session, user.id, lang)
            await callback.message.answer(t(lang, "rand_dice_done") + ach,
                                          reply_markup=tool_done(lang, "randp", "dice"))
        return
    if value == "coin":
        result = t(lang, "coin_heads") if secrets.randbelow(2) else t(lang, "coin_tails")
        text = t(lang, "rand_coin_result", result=result)
    elif value in ("10", "100", "1000"):
        high = int(value)
        text = t(lang, "rand_result", low=1, high=high, result=_rng.randint(1, high))
    else:
        await safe_answer(callback, t(lang, "error_generic"), alert=True)
        return
    ach = await _track(session, user.id, lang)
    await show(callback, text + ach, tool_done(lang, "randp", value))
    await safe_answer(callback)


@router.message(ToolStates.random_range, F.text, ~F.text.startswith("/"))
async def rand_custom(message: Message, session: AsyncSession, user: User, lang: str) -> None:
    rng = parse_range(message.text)
    if rng is None:
        await message.answer(t(lang, "rand_range_error"))
        return
    low, high = rng
    ach = await _track(session, user.id, lang)
    await message.answer(t(lang, "rand_result", low=fmt_num(low), high=fmt_num(high),
                           result=fmt_num(_rng.randint(low, high))) + ach,
                         reply_markup=tool_done(lang, "randp", "custom"))


# ------------------------------------------------------------------ sana va vaqt
@router.callback_query(ToolCB.filter(F.action == "date"))
async def date_start(callback: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.clear()
    await show(callback, t(lang, "date_choose"), date_ops(lang))
    await safe_answer(callback)


@router.callback_query(ToolCB.filter(F.action == "dateop"))
async def date_op(callback: CallbackQuery, callback_data: ToolCB, state: FSMContext,
                  session: AsyncSession, user: User, lang: str) -> None:
    op = callback_data.value
    if op not in DATE_OPS:
        await safe_answer(callback, t(lang, "error_generic"), alert=True)
        return
    if op == "now":
        now = now_local()
        text = t(lang, "date_now", date=now.strftime("%d.%m.%Y"), time=now.strftime("%H:%M:%S"),
                 weekday=t(lang, f"weekday_{now.weekday()}"), doy=now.timetuple().tm_yday,
                 week=now.isocalendar()[1], tz=str(now.tzinfo))
        ach = await _track(session, user.id, lang)
        await show(callback, text + ach, tool_done(lang, "dateop", "now"))
        await safe_answer(callback)
        return
    await state.set_state(ToolStates.date_input)
    await state.update_data(date_op=op)
    await show(callback, t(lang, f"date_prompt_{op}"), tool_done(lang, "date"))
    await safe_answer(callback)


@router.message(ToolStates.date_input, F.text, ~F.text.startswith("/"))
async def date_input(message: Message, state: FSMContext, session: AsyncSession, user: User, lang: str) -> None:
    day = parse_date(message.text)
    if day is None:
        await message.answer(t(lang, "date_error"))
        return
    op = (await state.get_data()).get("date_op", "until")
    today = today_local()
    if op == "until":
        delta = (day - today).days
        key = "date_until_future" if delta > 0 else ("date_until_today" if delta == 0 else "date_until_past")
        text = t(lang, key, date=day.strftime("%d.%m.%Y"), days=fmt_num(abs(delta)), weeks=abs(delta) // 7)
    elif op == "age":
        if day > today:
            await message.answer(t(lang, "date_age_future"))
            return
        years = today.year - day.year - ((today.month, today.day) < (day.month, day.day))
        days_total = (today - day).days
        text = t(lang, "date_age", years=years, days=fmt_num(days_total))
    else:  # weekday
        text = t(lang, "date_weekday", date=day.strftime("%d.%m.%Y"), weekday=t(lang, f"weekday_{day.weekday()}"))
    ach = await _track(session, user.id, lang)
    await message.answer(text + ach, reply_markup=tool_done(lang, "dateop", op))


@router.message(ToolStates.calc, ~F.text)
@router.message(ToolStates.convert, ~F.text)
@router.message(ToolStates.text, ~F.text)
@router.message(ToolStates.qr, ~F.text)
@router.message(ToolStates.random_range, ~F.text)
@router.message(ToolStates.date_input, ~F.text)
async def tool_non_text(message: Message, lang: str) -> None:
    await message.answer(t(lang, "tool_text_only"))
