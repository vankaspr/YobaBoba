from core.middlewares import logger
from database.models import Habits
from settings import bot


async def send_reminder(habit: Habits):
    """
    Sending a reminder to the user
    """
    user_id = habit.user_id
    habit_name = habit.name

    try:
        message_text = (
            f"⏰ Напоминание!\n\n"
            f"Пришло время выполнить вашу привычку:\n"
            f"<b>{habit_name}</b>\n\n"
            f"Не упустите ваш прогресс!🏅"
        )

        await bot.send_message(
            user_id,
            text=message_text,
            parse_mode="HTML"
        )
        logger.info(f"Reminder sent to chat: {user_id} for habit: {habit_name}")

    except Exception as e:
        logger.error(f"Error sending reminder to chat: {user_id}: {e}")
        return