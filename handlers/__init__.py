"""Routerlarni to'g'ri tartibda ulash."""
from aiogram import Router

from handlers import (
    admin,
    ai,
    economy,
    entertainment,
    errors,
    fallback,
    games,
    leaderboard,
    profile,
    settings,
    start,
    tools,
)


def setup_routers() -> Router:
    root = Router(name="root")
    root.include_routers(
        errors.router,
        start.router,       # buyruqlar har qanday holatda ishlaydi
        admin.router,
        ai.router,
        games.router,
        entertainment.router,
        profile.router,
        economy.router,
        leaderboard.router,
        tools.router,
        settings.router,
        fallback.router,    # har doim oxirida
    )
    return root
