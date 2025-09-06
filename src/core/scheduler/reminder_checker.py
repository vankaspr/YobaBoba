from datetime import datetime, timezone

from core.middlewares import logger
from core.services.should_send import should_send_reminder_now
from core.utilities.reminder_utils import send_reminder
from database import SessionLocal
from database.crud import get_habit_with_reminder_time


async def check_and_send_reminders():
    try:
        current_utc_time = datetime.now(timezone.utc).replace(second=0, microsecond=0)
        logger.debug(f"Checking reminders for time: {current_utc_time}")

        async with SessionLocal() as session:
            habits = await get_habit_with_reminder_time(session=session)
            logger.info(f"Processed {len(habits)} reminders")

            habits_to_remind = []

            for habit in habits:
                if should_send_reminder_now(habit):
                    habits_to_remind.append(habit)

            for habit in habits_to_remind:
                await send_reminder(habit)

        logger.debug(f"Sent reminders")

    except Exception as e:
        logger.error(f"Error sending or checking reminders: {e}")
