from datetime import date, timedelta
from core.middlewares import logger
from database import SessionLocal
from database.crud import get_users_with_active_habits, get_user_habits, get_checkin_by_date, get_checkin_in_period
from database.models import Checkins


async def daily_auto_skip():
    """
    Everyday check non-checkin habits
    """
    async with SessionLocal() as session:
        try:
            users = await get_users_with_active_habits(session)

            today = date.today()

            for user in users:
                habits = await get_user_habits(
                    session=session,
                    user_id=user.id,
                    only_active=True
                )

                for habit in habits:
                    if habit.frequency != "daily":
                        continue

                    has_checkin_this_week = await get_checkin_in_period(
                        session=session,
                        habit_id=habit.id,
                        start_date=today,
                        end_date=today
                    )

                    if not has_checkin_this_week:
                        new_checkin = Checkins(
                            habit_id=habit.id,
                            date=today,
                            status="skipped",
                        )
                        session.add(new_checkin)

                        if habit.current_streak > 0:
                            habit.current_streak = 0

            await session.commit()
            logger.debug("Успешная работа для фоновых скипов")

        except Exception as e:
            await session.rollback()
            logger.error(f"Ошибка в daily_auto_skip: {e}")


async def weekly_auto_skip():
    """
    Weekly check non-checkin habits
    """
    async with SessionLocal() as session:
        try:
            users = await get_users_with_active_habits(session)
            today = date.today()
            week_start = today - timedelta(days=today.weekday())

            for user in users:
                habits = await get_user_habits(
                    session=session,
                    user_id=user.id,
                    only_active=True
                )

                for habit in habits:
                    if habit.frequency != "weekly":
                        continue

                    has_checkin_this_week = await get_checkin_in_period(
                        session=session,
                        habit_id=habit.id,
                        start_date=week_start,
                        end_date=today
                    )

                    if not has_checkin_this_week:
                        new_checkin = Checkins(
                            habit_id=habit.id,
                            date=today,
                            status="skipped",
                        )
                        session.add(new_checkin)

                        if habit.current_streak > 0:
                            habit.current_streak = 0

            await session.commit()
            logger.debug("Успешная работа weekly_auto_skip")

        except Exception as e:
            await session.rollback()
            logger.error(f"Ошибка в weekly_auto_skip: {e}")


async def monthly_auto_skip():
    """
    Monthly check non-checkin habits
    """
    async with SessionLocal() as session:
        try:
            users = await get_users_with_active_habits(session)
            today = date.today()
            month_start = date(today.year, today.month, 1)

            for user in users:
                habits = await get_user_habits(
                    session=session,
                    user_id=user.id,
                    only_active=True
                )

                for habit in habits:
                    if habit.frequency != "monthly":
                        continue

                    has_checkin_this_week = await get_checkin_in_period(
                        session=session,
                        habit_id=habit.id,
                        start_date=month_start,
                        end_date=today
                    )

                    if not has_checkin_this_week:
                        new_checkin = Checkins(
                            habit_id=habit.id,
                            date=today,
                            status="skipped",
                        )
                        session.add(new_checkin)

                        if habit.current_streak > 0:
                            habit.current_streak = 0

            await session.commit()
            logger.debug("Успешная работа monthly_auto_skip")

        except Exception as e:
            await session.rollback()
            logger.error(f"Ошибка в monthly_auto_skip: {e}")
