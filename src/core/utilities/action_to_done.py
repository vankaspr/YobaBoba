from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from database.models import Habits
from settings import bot


async def send_done_congrats(habit: Habits):
    """
    Service function for sending greetings
    """
    user_id = habit.user_id

    message_text = (
        f"🎉 Поздравляем!\n\n"
        f"Ваша текущая привычка <b>{habit.name}</b> завершена!\n\n"
        f"Выберите дальнейшие действия:\n"
    )

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="▶️ Продолжить", callback_data=f"done:continue:{habit.id}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="♻️ Возобновить",
                    callback_data=f"done:reactivate_habit:{habit.id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🗑️ Завершить", callback_data=f"done:delete:{habit.id}"
                )
            ],
        ]
    )

    await bot.send_message(
        user_id, message_text, reply_markup=keyboard, parse_mode="HTML"
    )
