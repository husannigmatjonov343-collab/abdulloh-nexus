"""Bosh menyu va umumiy navigatsiya tugmalari."""
from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from keyboards.callbacks import Nav
from locales import t

# Bosh menyu tugmalari — brend nomlari barcha tillarda bir xil
MAIN_MENU: list[tuple[str, str]] = [
    ("🤖 AI CENTER", "ai"),
    ("🎮 GAMING CENTER", "games"),
    ("🌌 ENTERTAINMENT", "fun"),
    ("👤 MY PROFILE", "profile"),
    ("💎 NEXUS ECONOMY", "economy"),
    ("🏆 LEADERBOARD", "leaderboard"),
    ("🛠 TOOLS CENTER", "tools"),
    ("🎁 DAILY REWARDS", "daily"),
    ("⚙️ SETTINGS", "settings"),
    ("ℹ️ ABOUT BOT", "about"),
]


def main_menu(lang: str, is_admin: bool = False) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for text, target in MAIN_MENU:
        builder.button(text=text, callback_data=Nav(to=target))
    builder.adjust(2)
    if is_admin:
        builder.row(InlineKeyboardButton(text=t(lang, "btn_admin"), callback_data=Nav(to="admin").pack()))
    return builder.as_markup()


def home_button(lang: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=t(lang, "btn_home"), callback_data=Nav(to="home").pack())


def back_button(lang: str, target: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=t(lang, "btn_back"), callback_data=Nav(to=target).pack())


def nav_row(lang: str, back_to: str | None = None) -> list[InlineKeyboardButton]:
    row = []
    if back_to:
        row.append(back_button(lang, back_to))
    row.append(home_button(lang))
    return row


def only_nav(lang: str, back_to: str | None = None) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[nav_row(lang, back_to)])


def pagination_row(page: int, total_pages: int, make_cb) -> list[InlineKeyboardButton]:
    """make_cb(page) -> packed callback string"""
    row: list[InlineKeyboardButton] = []
    if total_pages <= 1:
        return row
    if page > 0:
        row.append(InlineKeyboardButton(text="◀️", callback_data=make_cb(page - 1)))
    row.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data=make_cb(page)))
    if page < total_pages - 1:
        row.append(InlineKeyboardButton(text="▶️", callback_data=make_cb(page + 1)))
    return row
