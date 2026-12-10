"""Callback ma'lumot fabrikalari (aiogram 3 CallbackData). Har biri < 64 bayt."""
from __future__ import annotations

from aiogram.filters.callback_data import CallbackData


class Nav(CallbackData, prefix="nav"):
    to: str


class AiCB(CallbackData, prefix="ai"):
    action: str            # mode | target | reset | stop
    value: str = ""


class GameCB(CallbackData, prefix="g"):
    action: str            # start | math | ans | giveup | again
    value: str = ""
    sid: int = 0


class FunCB(CallbackData, prefix="f"):
    action: str            # fact | question | joke | inspire | pers | pans | rps | rpsplay
    value: str = ""


class ProfCB(CallbackData, prefix="p"):
    action: str            # ach | stats | ref
    page: int = 0


class EcoCB(CallbackData, prefix="e"):
    action: str            # shop | item | buy | inv | equip | unequip | tx | missions | mclaim | comm | cclaim
    value: str = ""
    page: int = 0


class LbCB(CallbackData, prefix="lb"):
    board: str             # xp | coins | today | ref
    page: int = 0


class DailyCB(CallbackData, prefix="d"):
    action: str            # claim


class ToolCB(CallbackData, prefix="t"):
    action: str            # calc | conv | convcat | text | textop | pass | passlen | qr | rand | randp | date | dateop
    value: str = ""


class SetCB(CallbackData, prefix="s"):
    action: str            # lang | setlang | aireset
    value: str = ""


class AdmCB(CallbackData, prefix="adm"):
    action: str
    value: str = ""
    page: int = 0
