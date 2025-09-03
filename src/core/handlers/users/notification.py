from aiogram import Router, F
from aiogram.types import CallbackQuery

from core.filters import BannedUserFilter
from core.services import add_only_back_button

noti_router = Router()
noti_router.message.filter(BannedUserFilter())
noti_router.callback_query.filter(BannedUserFilter())


@noti_router.callback_query(F.data == "menu:notifications")
async def show_settings_for_notifications(call: CallbackQuery):
    """Show user settings for notifications"""
    await call.answer()
    await call.message.answer(
        "Здесь лежит всё касаемо настройки уведомлений",
        reply_markup=add_only_back_button(callback_data="menu:main_menu"),
        parse_mode="HTML"
    )
