from aiogram import Router, F
from aiogram.types import CallbackQuery

from core.filters import BannedUserFilter
from core.services import add_only_back_button

progress_router = Router()
progress_router.message.filter(BannedUserFilter())
progress_router.callback_query.filter(BannedUserFilter())


@progress_router.callback_query(F.data == "menu:progress")
async def show_user_habit_stats(call: CallbackQuery):
    """Show user habits statistic|progress bar"""
    await call.answer()
    await call.message.answer(
        "Здесь лежит статистика/прогресс пользователя",
        reply_markup=add_only_back_button(callback_data="menu:main_menu"),
        parse_mode="HTML"
    )
