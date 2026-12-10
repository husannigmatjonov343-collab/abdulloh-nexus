"""FSM holatlari."""
from aiogram.fsm.state import State, StatesGroup


class AIStates(StatesGroup):
    chatting = State()


class GameStates(StatesGroup):
    answering = State()


class ToolStates(StatesGroup):
    calc = State()
    convert = State()
    text = State()
    qr = State()
    random_range = State()
    date_input = State()


class AdminStates(StatesGroup):
    broadcast = State()
    broadcast_confirm = State()
    find_user = State()
    coins_amount = State()
    setting_value = State()
