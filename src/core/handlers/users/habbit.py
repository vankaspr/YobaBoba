from aiogram import Router, F
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import CallbackQuery

from core.filters import BannedUserFilter

habit_router = Router()
habit_router.message.filter(BannedUserFilter())
habit_router.callback_query.filter(BannedUserFilter())


class HabitStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_description = State()
    waiting_for_frequency = State()
    waiting_for_target_streak = State()
    waiting_for_reminder_time = State()
    waiting_for_confirmation = State()


@habit_router.callback_query(F.data == "yes_to_add")
async def confirm_yes_to_add(call: CallbackQuery):
    pass


@habit_router.callback_query(F.data == "yes_to_edit")
async def confirm_yes_to_edit(call: CallbackQuery):
    pass


@habit_router.callback_query(F.data == "yes_to_delete")
async def confirm_yes_to_delete(call: CallbackQuery):
    pass


@habit_router.callback_query(F.data == "delete_all")
async def confirm_yes_to_delete_all(call: CallbackQuery):
    pass
