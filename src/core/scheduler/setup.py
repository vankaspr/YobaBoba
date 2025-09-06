from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from core.scheduler.auto_skip import (
    daily_auto_skip,
    weekly_auto_skip,
    monthly_auto_skip,
)
from core.scheduler.habit_checker import check_habit_completion
from core.scheduler.reminder_checker import check_and_send_reminders
from core.services.frequency_services import last_day_of_month


def setup_scheduler() -> AsyncIOScheduler:
    """
    Create a header and add shuffles to it.
    """

    scheduler = AsyncIOScheduler()

    scheduler.add_job(
        daily_auto_skip, trigger=CronTrigger(hour=23, minute=58), id="daily_auto_skip"
    )

    scheduler.add_job(
        weekly_auto_skip,
        trigger=CronTrigger(day_of_week="6", hour=23, minute=58),
        id="weekly_auto_skip",
    )

    scheduler.add_job(
        monthly_auto_skip,
        trigger=CronTrigger(day=last_day_of_month(), hour=23, minute=58),
        id="monthly_auto_skip",
    )

    scheduler.add_job(
        check_habit_completion,
        trigger=CronTrigger(hour=23, minute=59),
        id="check_habit_completion",
    )

    scheduler.add_job(
        check_and_send_reminders,
        trigger=CronTrigger(minute="*"),
        id="reminders_checker",
    )

    return scheduler
