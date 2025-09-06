from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from core.middlewares import logger
from database.models import Habits


def should_send_reminder_now(habit: Habits) -> bool:
    """
    Checks if you need to send a reminder for a habit right now
    based on its time zone
    """

    if not habit.reminder_time or not habit.timezone:
        return False

    try:
        current_utc = datetime.now(timezone.utc)

        habit_timezone = ZoneInfo(habit.timezone)
        current_local_time = current_utc.astimezone(habit_timezone).time()

        current_local_time = current_local_time.replace(second=0, microsecond=0)
        reminder_time = habit.reminder_time.replace(second=0, microsecond=0)

        return current_local_time == reminder_time

    except Exception as e:
        logger.error(f"Error checking reminder for habit {habit.id}: {e}")
        return False
