from datetime import datetime

from core.middlewares import logger
from core.utilities.reminder_utils import send_reminder
from database import SessionLocal
from database.crud import get_reminder_time_for_active_habit


async def check_and_send_reminders():
    try:
        current_time = datetime.now().time().replace(second=0, microsecond=0)
        logger.debug(f"Checking reminders for time: {current_time}")

        async with SessionLocal() as session:
            habits = await get_reminder_time_for_active_habit(session=session, current_time=current_time)

            for habit in habits:
                await send_reminder(habit)

        logger.info(f"Processed {len(habits)} reminders")

    except Exception as e:
        logger.error(f"Error sending or checking reminders: {e}")