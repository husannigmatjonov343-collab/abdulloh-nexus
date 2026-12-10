"""Ma'lumotnoma: o'yinlar, yutuqlar, do'kon, missiyalar.

Bu ro'yxatlar bot ishga tushganda bazaga sinxronlanadi (seed).
Nomlar va tavsiflar tarjimalarda (locales) saqlanadi: kalitlar
"ach_<code>", "item_<code>", "mission_<code>".
"""
from __future__ import annotations

# code, xp, coins, time_limit (sekund)
GAME_DEFS: list[dict] = [
    {"code": "quiz", "xp": 15, "coins": 8, "time_limit": 60},
    {"code": "math_easy", "xp": 8, "coins": 4, "time_limit": 30},
    {"code": "math_medium", "xp": 15, "coins": 7, "time_limit": 45},
    {"code": "math_hard", "xp": 25, "coins": 12, "time_limit": 60},
    {"code": "word", "xp": 15, "coins": 8, "time_limit": 90},
    {"code": "riddle", "xp": 20, "coins": 10, "time_limit": 180},
    {"code": "truefalse", "xp": 8, "coins": 4, "time_limit": 45},
    {"code": "guess", "xp": 15, "coins": 6, "time_limit": 300},
    {"code": "daily_challenge", "xp": 60, "coins": 50, "time_limit": 120},
]

# Shartlar achievement_service'da tekshiriladi
ACHIEVEMENT_DEFS: list[dict] = [
    {"code": "first_game", "icon": "🎮", "xp": 20, "coins": 20},
    {"code": "games_25", "icon": "🕹", "xp": 60, "coins": 60},
    {"code": "games_100", "icon": "👾", "xp": 200, "coins": 200},
    {"code": "quiz_master", "icon": "🧠", "xp": 100, "coins": 100},
    {"code": "ai_explorer", "icon": "🤖", "xp": 50, "coins": 40},
    {"code": "streak_7", "icon": "🔥", "xp": 100, "coins": 100},
    {"code": "streak_30", "icon": "☄️", "xp": 400, "coins": 400},
    {"code": "level_5", "icon": "⭐", "xp": 0, "coins": 100},
    {"code": "level_10", "icon": "🌟", "xp": 0, "coins": 250},
    {"code": "rich", "icon": "💰", "xp": 80, "coins": 0},
    {"code": "referral_3", "icon": "🤝", "xp": 100, "coins": 150},
    {"code": "tool_master", "icon": "🛠", "xp": 50, "coins": 50},
    {"code": "shopper", "icon": "🛍", "xp": 30, "coins": 0},
]

# kind: badge (profil nishoni), boost (2x XP 1 soat), freeze (seriyani himoya)
SHOP_DEFS: list[dict] = [
    {"code": "badge_star", "icon": "🌟", "kind": "badge", "price": 300},
    {"code": "badge_fire", "icon": "🔥", "kind": "badge", "price": 500},
    {"code": "badge_diamond", "icon": "💎", "kind": "badge", "price": 1000},
    {"code": "badge_crown", "icon": "👑", "kind": "badge", "price": 2500},
    {"code": "badge_rocket", "icon": "🚀", "kind": "badge", "price": 5000},
    {"code": "xp_boost", "icon": "⚡", "kind": "boost", "price": 200},
    {"code": "streak_freeze", "icon": "🧊", "kind": "freeze", "price": 250},
]

# Kunlik missiyalar: code, target, coins, xp
MISSION_DEFS: list[dict] = [
    {"code": "daily_bonus", "target": 1, "coins": 15, "xp": 10},
    {"code": "play_games", "target": 3, "coins": 30, "xp": 25},
    {"code": "win_games", "target": 2, "coins": 30, "xp": 25},
    {"code": "use_ai", "target": 2, "coins": 20, "xp": 15},
    {"code": "use_tools", "target": 1, "coins": 15, "xp": 10},
]

MISSIONS_BY_CODE = {m["code"]: m for m in MISSION_DEFS}
GAMES_BY_CODE = {g["code"]: g for g in GAME_DEFS}

COMMUNITY_REWARD = {"coins": 40, "xp": 30}
XP_BOOST_MINUTES = 60
