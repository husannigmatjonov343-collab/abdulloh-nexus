"""Daraja tizimi (sof funksiyalar).

L darajaga yetish uchun jami XP: 50 * L * (L - 1)
  2-daraja: 100 XP, 3: 300, 5: 1000, 10: 4500, 20: 19000
"""
from __future__ import annotations

import math

MAX_LEVEL = 100

LEVEL_TITLES = [
    (1, "🌱 Yangi kelgan"),
    (3, "⚡ Izlanuvchi"),
    (5, "🔮 Nexus sayyohi"),
    (10, "🛡 Nexus jangchisi"),
    (15, "💠 Kiber-ustoz"),
    (20, "🌌 Galaktika qahramoni"),
    (30, "👑 Nexus afsonasi"),
    (50, "🚀 Abadiy Nexus"),
]


def xp_for_level(level: int) -> int:
    level = max(1, level)
    return 50 * level * (level - 1)


def level_from_xp(xp: int) -> int:
    if xp <= 0:
        return 1
    # 50L^2 - 50L - xp = 0  ->  L = (1 + sqrt(1 + 4*xp/50)) / 2
    level = int((1 + math.sqrt(1 + 4 * xp / 50)) / 2)
    # suzuvchi nuqta xatolarini tuzatish
    while xp_for_level(level + 1) <= xp:
        level += 1
    while level > 1 and xp_for_level(level) > xp:
        level -= 1
    return min(level, MAX_LEVEL)


def level_progress(xp: int) -> tuple[int, int, int]:
    """(daraja, joriy darajadagi XP, keyingi darajagacha kerakli XP)"""
    level = level_from_xp(xp)
    start = xp_for_level(level)
    end = xp_for_level(level + 1)
    return level, xp - start, end - start


def level_title(level: int) -> str:
    title = LEVEL_TITLES[0][1]
    for min_level, name in LEVEL_TITLES:
        if level >= min_level:
            title = name
    return title


def level_up_bonus(level: int) -> int:
    """Yangi darajaga chiqqanda beriladigan tangalar."""
    return 20 * level
