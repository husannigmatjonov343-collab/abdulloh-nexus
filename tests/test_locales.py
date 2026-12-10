"""Tarjimalar to'liqligi: har bir kalit 3 tilda, placeholderlar bir xil, koddagi kalitlar mavjud."""
import re
import string
from pathlib import Path

from data.catalog import ACHIEVEMENT_DEFS, MISSION_DEFS, SHOP_DEFS
from locales.texts import TEXTS

ROOT = Path(__file__).resolve().parent.parent
LANGS = ("uz", "ru", "en")


def _placeholders(text: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def test_all_languages_present():
    for key, entry in TEXTS.items():
        for lang in LANGS:
            assert entry.get(lang), f"{key}: '{lang}' tarjimasi yo'q"


def test_placeholders_match():
    for key, entry in TEXTS.items():
        base = _placeholders(entry["uz"])
        for lang in LANGS:
            assert _placeholders(entry[lang]) == base, f"{key}: '{lang}' placeholderlari farq qiladi"


def test_static_keys_used_in_code_exist():
    pattern = re.compile(r"\bt\(\s*[a-z_.]+\s*,\s*\"([a-z0-9_]+)\"\s*[,)]")
    missing = set()
    for path in ROOT.rglob("*.py"):
        if "tests" in path.parts or "migrations" in path.parts:
            continue
        for key in pattern.findall(path.read_text(encoding="utf-8")):
            if key not in TEXTS:
                missing.add(f"{path.name}: {key}")
    assert not missing, f"Topilmagan kalitlar: {sorted(missing)}"


def test_dynamic_keys_exist():
    dynamic = []
    dynamic += [f"ach_{a['code']}" for a in ACHIEVEMENT_DEFS] + [f"ach_{a['code']}_desc" for a in ACHIEVEMENT_DEFS]
    dynamic += [f"item_{s['code']}" for s in SHOP_DEFS] + [f"item_{s['code']}_desc" for s in SHOP_DEFS]
    dynamic += [f"mission_{m['code']}" for m in MISSION_DEFS] + ["mission_not_done", "mission_claimed", "mission_unknown"]
    dynamic += [f"ai_mode_{m}" for m in ("chat", "assistant", "generate", "translate", "summarize", "homework", "creative", "code", "qa")]
    dynamic += [f"ai_hint_{m}" for m in ("chat", "assistant", "generate", "translate", "summarize", "homework", "creative", "code", "qa")]
    dynamic += [f"ai_error_{k}" for k in ("disabled", "timeout", "rate_limit", "api", "network")]
    dynamic += [f"math_{d}" for d in ("easy", "medium", "hard")]
    dynamic += [f"rps_{r}" for r in ("win", "lose", "draw")] + ["guess_higher", "guess_lower"]
    dynamic += [f"lb_tab_{b}" for b in ("xp", "coins", "today", "ref")] + [f"lb_title_{b}" for b in ("xp", "coins", "today", "ref")]
    dynamic += [f"conv_{c}" for c in ("length", "mass", "temperature", "speed", "area", "volume", "data", "time")]
    dynamic += [f"textop_{o}" for o in ("upper", "lower", "title", "reverse", "count", "lat2cyr", "cyr2lat", "nospace")]
    dynamic += [f"dateop_{o}" for o in ("now", "until", "age", "weekday")] + [f"date_prompt_{o}" for o in ("until", "age", "weekday")]
    dynamic += [f"date_until_{o}" for o in ("future", "today", "past")] + [f"weekday_{i}" for i in range(7)]
    dynamic += [f"calc_error_{e}" for e in ("syntax", "zero", "big", "power")]
    dynamic += [f"community_{s}" for s in ("claimed", "not_reached", "no_contribution")]
    dynamic += [f"tx_{k}" for k in ("daily", "game", "purchase", "achievement", "mission", "referral",
                                    "referral_welcome", "level_up", "community", "admin")]
    dynamic += [f"set_{k}" for k in ("daily_reward_base", "daily_reward_step", "ai_daily_limit",
                                     "game_daily_coin_limit", "referral_reward_coins", "community_goal")]
    dynamic += ["adm_btn_ban", "adm_btn_unban", "adm_btn_maint_on", "adm_btn_maint_off", "adm_maint_on", "adm_maint_off",
                "on", "off", "shop_no_money", "shop_owned", "game_unavailable", "daily_challenge_done"]
    missing = [k for k in dynamic if k not in TEXTS]
    assert not missing, f"Topilmagan dinamik kalitlar: {missing}"


BUTTON_KEYS_EXTRA = {
    "math_easy", "math_medium", "math_hard", "rand_dice", "rand_coin", "rand_custom", "pass_simple",
    *(f"conv_{c}" for c in ("length", "mass", "temperature", "speed", "area", "volume", "data", "time")),
    *(f"ai_mode_{m}" for m in ("chat", "assistant", "generate", "translate", "summarize", "homework", "creative", "code", "qa")),
}


def test_button_texts_have_no_html():
    """Inline tugma matnlari HTML sifatida o'qilmaydi — teg va entity bo'lmasligi kerak."""
    for key, entry in TEXTS.items():
        if key.startswith(("btn_", "adm_btn_", "lb_tab_", "textop_", "dateop_")) or key in BUTTON_KEYS_EXTRA:
            for lang in LANGS:
                assert "<" not in entry[lang] and "&amp;" not in entry[lang], f"{key}/{lang}: tugmada HTML"
