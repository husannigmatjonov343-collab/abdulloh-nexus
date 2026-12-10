"""Bo'limlar uchun inline klaviaturalar."""
from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from data.content import PERSONALITY_QUESTIONS, QUIZ, loc
from keyboards.callbacks import (
    AdmCB,
    AiCB,
    DailyCB,
    EcoCB,
    FunCB,
    GameCB,
    LbCB,
    Nav,
    ProfCB,
    SetCB,
    ToolCB,
)
from keyboards.main import nav_row
from locales import LANGUAGE_LABELS, t
from services.ai_service import TRANSLATE_TARGETS

AI_MODE_ICONS = {
    "chat": "💬", "assistant": "🧑‍💼", "generate": "✍️", "translate": "🌐", "summarize": "📝",
    "homework": "📚", "creative": "🎨", "code": "💻", "qa": "❓",
}
TRANSLATE_FLAGS = {"uz": "🇺🇿", "ru": "🇷🇺", "en": "🇬🇧", "tr": "🇹🇷", "de": "🇩🇪", "ar": "🇸🇦", "ko": "🇰🇷", "zh": "🇨🇳"}


# ------------------------------------------------------------------ AI
def ai_menu(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for mode, icon in AI_MODE_ICONS.items():
        b.button(text=f"{icon} {t(lang, 'ai_mode_' + mode)}", callback_data=AiCB(action="mode", value=mode))
    b.adjust(2)
    b.row(*nav_row(lang))
    return b.as_markup()


def ai_translate_targets(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for code in TRANSLATE_TARGETS:
        b.button(text=f"{TRANSLATE_FLAGS.get(code, '')} {code.upper()}", callback_data=AiCB(action="target", value=code))
    b.adjust(4)
    b.row(*nav_row(lang, "ai"))
    return b.as_markup()


def ai_session(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_ai_reset"), callback_data=AiCB(action="reset"))
    b.button(text=t(lang, "btn_ai_stop"), callback_data=AiCB(action="stop"))
    b.adjust(2)
    return b.as_markup()


# ------------------------------------------------------------------ GAMES
def games_menu(lang: str, daily_done: bool) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_quiz"), callback_data=GameCB(action="start", value="quiz"))
    b.button(text=t(lang, "btn_math"), callback_data=GameCB(action="math"))
    b.button(text=t(lang, "btn_word"), callback_data=GameCB(action="start", value="word"))
    b.button(text=t(lang, "btn_riddle"), callback_data=GameCB(action="start", value="riddle"))
    b.button(text=t(lang, "btn_truefalse"), callback_data=GameCB(action="start", value="truefalse"))
    b.button(text=t(lang, "btn_guess"), callback_data=GameCB(action="start", value="guess"))
    b.adjust(2)
    daily_text = t(lang, "btn_daily_challenge") + (" ✅" if daily_done else "")
    b.row(InlineKeyboardButton(text=daily_text, callback_data=GameCB(action="start", value="daily_challenge").pack()))
    b.row(InlineKeyboardButton(text=t(lang, "btn_leaderboard"), callback_data=Nav(to="leaderboard").pack()),
          InlineKeyboardButton(text=t(lang, "btn_achievements"), callback_data=ProfCB(action="ach").pack()))
    b.row(*nav_row(lang))
    return b.as_markup()


def math_menu(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for level in ("easy", "medium", "hard"):
        b.button(text=t(lang, f"math_{level}"), callback_data=GameCB(action="start", value=f"math_{level}"))
    b.adjust(3)
    b.row(*nav_row(lang, "games"))
    return b.as_markup()


def quiz_options(lang: str, state: dict, sid: int) -> InlineKeyboardMarkup:
    question = QUIZ[state["q"]]
    letters = "ABCD"
    b = InlineKeyboardBuilder()
    for pos, original_idx in enumerate(state["order"]):
        text = str(loc(question["options"][original_idx], lang))
        b.button(text=f"{letters[pos]}) {text}", callback_data=GameCB(action="ans", value=str(pos), sid=sid))
    b.adjust(1)
    b.row(InlineKeyboardButton(text=t(lang, "btn_giveup"), callback_data=GameCB(action="giveup", sid=sid).pack()))
    return b.as_markup()


def true_false_options(lang: str, sid: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_true"), callback_data=GameCB(action="ans", value="1", sid=sid))
    b.button(text=t(lang, "btn_false"), callback_data=GameCB(action="ans", value="0", sid=sid))
    b.adjust(2)
    b.row(InlineKeyboardButton(text=t(lang, "btn_giveup"), callback_data=GameCB(action="giveup", sid=sid).pack()))
    return b.as_markup()


def giveup_kb(lang: str, sid: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=t(lang, "btn_giveup"), callback_data=GameCB(action="giveup", sid=sid).pack())
    ]])


def after_game(lang: str, code: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    if code != "daily_challenge":
        b.button(text=t(lang, "btn_play_again"), callback_data=GameCB(action="start", value=code))
    b.button(text=t(lang, "btn_games"), callback_data=Nav(to="games"))
    b.adjust(2)
    b.row(*nav_row(lang))
    return b.as_markup()


# ------------------------------------------------------------------ ENTERTAINMENT
def fun_menu(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_fact"), callback_data=FunCB(action="fact"))
    b.button(text=t(lang, "btn_question"), callback_data=FunCB(action="question"))
    b.button(text=t(lang, "btn_joke"), callback_data=FunCB(action="joke"))
    b.button(text=t(lang, "btn_inspire"), callback_data=FunCB(action="inspire"))
    b.button(text=t(lang, "btn_personality"), callback_data=FunCB(action="pers"))
    b.button(text=t(lang, "btn_trivia"), callback_data=GameCB(action="start", value="truefalse"))
    b.button(text=t(lang, "btn_rps"), callback_data=FunCB(action="rps"))
    b.button(text=t(lang, "btn_guess"), callback_data=GameCB(action="start", value="guess"))
    b.adjust(2)
    b.row(*nav_row(lang))
    return b.as_markup()


def fun_more(lang: str, action: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_more"), callback_data=FunCB(action=action))
    b.adjust(1)
    b.row(*nav_row(lang, "fun"))
    return b.as_markup()


def personality_options(lang: str, index: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for i, option in enumerate(PERSONALITY_QUESTIONS[index]["options"]):
        b.button(text=loc(option, lang), callback_data=FunCB(action="pans", value=f"{index}-{i}"))
    b.adjust(1)
    b.row(*nav_row(lang, "fun"))
    return b.as_markup()


def rps_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="🪨", callback_data=FunCB(action="rpsplay", value="rock"))
    b.button(text="✂️", callback_data=FunCB(action="rpsplay", value="scissors"))
    b.button(text="📄", callback_data=FunCB(action="rpsplay", value="paper"))
    b.adjust(3)
    b.row(*nav_row(lang, "fun"))
    return b.as_markup()


# ------------------------------------------------------------------ PROFILE
def profile_menu(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_achievements"), callback_data=ProfCB(action="ach"))
    b.button(text=t(lang, "btn_stats"), callback_data=ProfCB(action="stats"))
    b.button(text=t(lang, "btn_inventory"), callback_data=EcoCB(action="inv"))
    b.button(text=t(lang, "btn_referral"), callback_data=ProfCB(action="ref"))
    b.button(text=t(lang, "btn_transactions"), callback_data=EcoCB(action="tx"))
    b.button(text=t(lang, "btn_language"), callback_data=SetCB(action="lang"))
    b.adjust(2)
    b.row(*nav_row(lang))
    return b.as_markup()


# ------------------------------------------------------------------ ECONOMY
def economy_menu(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_shop"), callback_data=EcoCB(action="shop"))
    b.button(text=t(lang, "btn_inventory"), callback_data=EcoCB(action="inv"))
    b.button(text=t(lang, "btn_missions"), callback_data=EcoCB(action="missions"))
    b.button(text=t(lang, "btn_community"), callback_data=EcoCB(action="comm"))
    b.button(text=t(lang, "btn_transactions"), callback_data=EcoCB(action="tx"))
    b.button(text=t(lang, "btn_referral"), callback_data=ProfCB(action="ref"))
    b.button(text=t(lang, "btn_daily"), callback_data=Nav(to="daily"))
    b.adjust(2)
    b.row(*nav_row(lang))
    return b.as_markup()


# ------------------------------------------------------------------ LEADERBOARD
def leaderboard_tabs(lang: str, active: str) -> list[InlineKeyboardButton]:
    tabs = [("xp", "lb_tab_xp"), ("coins", "lb_tab_coins"), ("today", "lb_tab_today"), ("ref", "lb_tab_ref")]
    return [
        InlineKeyboardButton(
            text=("• " if key == active else "") + t(lang, label),
            callback_data=LbCB(board=key, page=0).pack(),
        )
        for key, label in tabs
    ]


# ------------------------------------------------------------------ DAILY
def daily_menu(lang: str, can_claim: bool) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    if can_claim:
        b.button(text=t(lang, "btn_claim"), callback_data=DailyCB(action="claim"))
    b.button(text=t(lang, "btn_missions"), callback_data=EcoCB(action="missions"))
    b.button(text=t(lang, "btn_daily_challenge"), callback_data=GameCB(action="start", value="daily_challenge"))
    b.button(text=t(lang, "btn_community"), callback_data=EcoCB(action="comm"))
    b.adjust(1)
    b.row(*nav_row(lang))
    return b.as_markup()


# ------------------------------------------------------------------ TOOLS
def tools_menu(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_calc"), callback_data=ToolCB(action="calc"))
    b.button(text=t(lang, "btn_conv"), callback_data=ToolCB(action="conv"))
    b.button(text=t(lang, "btn_text"), callback_data=ToolCB(action="text"))
    b.button(text=t(lang, "btn_pass"), callback_data=ToolCB(action="pass"))
    b.button(text=t(lang, "btn_qr"), callback_data=ToolCB(action="qr"))
    b.button(text=t(lang, "btn_rand"), callback_data=ToolCB(action="rand"))
    b.button(text=t(lang, "btn_date"), callback_data=ToolCB(action="date"))
    b.adjust(2)
    b.row(*nav_row(lang))
    return b.as_markup()


CONVERTER_CATEGORIES = ("length", "mass", "temperature", "speed", "area", "volume", "data", "time")


def converter_categories(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for cat in CONVERTER_CATEGORIES:
        b.button(text=t(lang, f"conv_{cat}"), callback_data=ToolCB(action="convcat", value=cat))
    b.adjust(2)
    b.row(*nav_row(lang, "tools"))
    return b.as_markup()


TEXT_OPS = ("upper", "lower", "title", "reverse", "count", "lat2cyr", "cyr2lat", "nospace")


def text_ops(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for op in TEXT_OPS:
        b.button(text=t(lang, f"textop_{op}"), callback_data=ToolCB(action="textop", value=op))
    b.adjust(2)
    b.row(*nav_row(lang, "tools"))
    return b.as_markup()


def password_lengths(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for length in (8, 12, 16, 24, 32):
        b.button(text=str(length), callback_data=ToolCB(action="passlen", value=str(length)))
    b.button(text=t(lang, "pass_simple"), callback_data=ToolCB(action="passlen", value="16s"))
    b.adjust(5, 1)
    b.row(*nav_row(lang, "tools"))
    return b.as_markup()


def random_presets(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="1–10", callback_data=ToolCB(action="randp", value="10"))
    b.button(text="1–100", callback_data=ToolCB(action="randp", value="100"))
    b.button(text="1–1000", callback_data=ToolCB(action="randp", value="1000"))
    b.button(text=t(lang, "rand_dice"), callback_data=ToolCB(action="randp", value="dice"))
    b.button(text=t(lang, "rand_coin"), callback_data=ToolCB(action="randp", value="coin"))
    b.button(text=t(lang, "rand_custom"), callback_data=ToolCB(action="randp", value="custom"))
    b.adjust(3, 2, 1)
    b.row(*nav_row(lang, "tools"))
    return b.as_markup()


DATE_OPS = ("now", "until", "age", "weekday")


def date_ops(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for op in DATE_OPS:
        b.button(text=t(lang, f"dateop_{op}"), callback_data=ToolCB(action="dateop", value=op))
    b.adjust(2)
    b.row(*nav_row(lang, "tools"))
    return b.as_markup()


def tool_done(lang: str, again_action: str, again_value: str = "") -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_again"), callback_data=ToolCB(action=again_action, value=again_value))
    b.button(text=t(lang, "btn_tools"), callback_data=Nav(to="tools"))
    b.adjust(2)
    b.row(*nav_row(lang))
    return b.as_markup()


# ------------------------------------------------------------------ SETTINGS
def settings_menu(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "btn_language"), callback_data=SetCB(action="lang"))
    b.button(text=t(lang, "btn_inventory"), callback_data=EcoCB(action="inv"))
    b.button(text=t(lang, "btn_help"), callback_data=SetCB(action="help"))
    b.adjust(1)
    b.row(*nav_row(lang))
    return b.as_markup()


def language_kb(lang: str, back_to: str | None = "settings") -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for code, label in LANGUAGE_LABELS.items():
        b.button(text=("✅ " if code == lang else "") + label, callback_data=SetCB(action="setlang", value=code))
    b.adjust(1)
    if back_to:
        b.row(*nav_row(lang, back_to))
    return b.as_markup()


# ------------------------------------------------------------------ ADMIN
def admin_menu(lang: str, maintenance: bool) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "adm_btn_stats"), callback_data=AdmCB(action="stats"))
    b.button(text=t(lang, "adm_btn_db"), callback_data=AdmCB(action="db"))
    b.button(text=t(lang, "adm_btn_broadcast"), callback_data=AdmCB(action="bc"))
    b.button(text=t(lang, "adm_btn_users"), callback_data=AdmCB(action="users"))
    b.button(text=t(lang, "adm_btn_find"), callback_data=AdmCB(action="find"))
    b.button(
        text=t(lang, "adm_btn_maint_off" if maintenance else "adm_btn_maint_on"),
        callback_data=AdmCB(action="maint", value="0" if maintenance else "1"),
    )
    b.button(text=t(lang, "adm_btn_settings"), callback_data=AdmCB(action="settings"))
    b.button(text=t(lang, "adm_btn_errors"), callback_data=AdmCB(action="errors"))
    b.button(text=t(lang, "adm_btn_logs"), callback_data=AdmCB(action="logs"))
    b.adjust(2)
    b.row(*nav_row(lang))
    return b.as_markup()


def admin_back(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[nav_row(lang, "admin")])


def admin_user_card(lang: str, user_id: int, banned: bool) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=t(lang, "adm_btn_unban" if banned else "adm_btn_ban"),
             callback_data=AdmCB(action="unban" if banned else "ban", value=str(user_id)))
    b.button(text=t(lang, "adm_btn_add_coins"), callback_data=AdmCB(action="addc", value=str(user_id)))
    b.button(text=t(lang, "adm_btn_sub_coins"), callback_data=AdmCB(action="subc", value=str(user_id)))
    b.adjust(1, 2)
    b.row(InlineKeyboardButton(text=t(lang, "adm_btn_users"), callback_data=AdmCB(action="users").pack()))
    b.row(*nav_row(lang, "admin"))
    return b.as_markup()


def confirm_kb(lang: str, yes_cb: str, no_cb: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=t(lang, "btn_yes"), callback_data=yes_cb),
        InlineKeyboardButton(text=t(lang, "btn_no"), callback_data=no_cb),
    ]])
