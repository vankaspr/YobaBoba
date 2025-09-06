from typing import Optional, List
from sqlalchemy import select, update, and_, func, delete
from sqlalchemy.exc import SQLAlchemyError

from sqlalchemy.ext.asyncio import AsyncSession

from database.models import User, BanRecord, Habits, Checkins
from core.middlewares import logger
from datetime import datetime, timezone, time, date


async def get_or_create_user(session: AsyncSession, telegram_user) -> User:
    try:
        result = await session.execute(select(User).where(User.id == telegram_user.id))
        user = result.scalar_one_or_none()

        if user is None:
            user = User(
                id=telegram_user.id, username=telegram_user.username, is_banned=False
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)

        return user
    except SQLAlchemyError as e:
        await session.rollback()
        logger.error(f"Ошибка при создании пользователя {telegram_user.id}: {e}")
        raise


async def get_user_by_id(session: AsyncSession, user_id: int) -> Optional[User]:
    try:
        query = select(User).where(User.id == user_id)
        result = await session.execute(query)
        return result.scalar_one_or_none()
    except SQLAlchemyError as e:
        logger.error(f"Проблемы с нахождением этого бублика {user_id}: {e}")
        return None


async def get_user_by_username(session: AsyncSession, username: str) -> Optional[User]:
    try:
        query = select(User).where(User.username == username)
        result = await session.execute(query)
        return result.scalar_one_or_none()
    except SQLAlchemyError as e:
        logger.error(f"Проблемы с нахождением этого бублика {username}: {e}")
        return None


async def get_all_users(
        session: AsyncSession,
) -> List[User]:
    """
    Get all users from DB
    """
    try:
        result = await session.execute(select(User))
        return list(result.scalars().all())
    except SQLAlchemyError as e:
        logger.error(f"Error getting all users: {e}")
        return []


async def bun_user(
        session: AsyncSession,
        user_id: int,
        ban_reason: str = "Причина не указана",
        banned_by: int | None = None,
) -> None:
    """ban user by ID"""
    user = await get_user_by_id(session, user_id)

    user.is_banned = True

    ban_record = BanRecord(
        user_id=user_id,
        ban_reason=ban_reason,
        banned_by=banned_by,
        is_active=True,
        unban_date=None,
        unbanned_by=None,
        unban_reason=None,
    )

    session.add(ban_record)
    await session.commit()


async def unban_user(
        session: AsyncSession,
        user_id: int,
        unbanned_by: int | None = None,
        unban_reason: str = "Причина не указана",
) -> None:
    """unban user by ID"""
    user = await get_user_by_id(session, user_id)

    user.is_banned = False

    stmt = (
        update(BanRecord)
        .where(
            and_(
                BanRecord.user_id == user_id,
                BanRecord.is_active.is_(True),
            )
        )
        .values(
            is_active=False,
            unbanned_by=unbanned_by,
            unban_date=datetime.now(timezone.utc),
            unban_reason=unban_reason,
        )
    )

    await session.execute(stmt)
    await session.commit()


async def get_active_ban_count(session: AsyncSession) -> int:
    """Returns the number of active bans"""
    stmt = (
        select(func.count()).select_from(BanRecord).where(BanRecord.is_active == True)
    )
    result = await session.execute(stmt)
    return result.scalar_one_or_none() or 0


async def get_active_bans_list(session: AsyncSession) -> list[tuple[BanRecord, str]]:
    """Returns a list of active bans with username"""
    stmt = (
        select(BanRecord, User.username)
        .join(User, BanRecord.user_id == User.id)
        .where(BanRecord.is_active == True)
        .order_by(BanRecord.ban_date.desc())
    )
    result = await session.execute(stmt)
    return result.all()


async def get_all_active_user_ids(session: AsyncSession) -> list[int]:
    """returns the list of IDs of all active (not banned) users"""
    try:
        query = select(User.id).where(User.is_banned == False)
        result = await session.execute(query)
        return result.scalars().all()

    except SQLAlchemyError as e:
        logger.error(f"Ошибка при получении ID активных пользователей: {e}")
        return []


async def create_new_habit(
        session: AsyncSession,
        user_id: int,
        name: str,
        frequency: str,
        target_streak: int = 21,
        description: Optional[str] = None,
        reminder_time: Optional[time] = None,
        timezone_name: str = None,

) -> Optional[Habits]:
    """
    Create new habit for user
    """
    try:
        user = await get_user_by_id(session, user_id)
        if not user:
            logger.error(f"User {user_id} not found")
            return None

        new_habit = Habits(
            user_id=user_id,
            name=name,
            description=description,
            frequency=frequency,
            target_streak=target_streak,
            current_streak=0,
            longest_streak=0,
            creation_date=datetime.now(timezone.utc),
            reminder_time=reminder_time,
            timezone=timezone_name,
            is_active=True,
        )

        session.add(new_habit)
        await session.commit()
        await session.refresh(new_habit)
        return new_habit

    except SQLAlchemyError as e:
        await session.rollback()
        logger.error(f"Error create new habit: {e}")
        return None


async def get_habit_by_id(
        session: AsyncSession,
        habit_id: int,
) -> Optional[Habits]:
    """
    Get habit by ID
    """
    try:
        result = await session.execute(
            select(Habits).where(Habits.id == habit_id)
        )
        return result.scalar_one_or_none()

    except SQLAlchemyError as e:
        logger.error(f"Error get habit by ID: {e}")
        return None


async def edit_habit(
        session: AsyncSession,
        habit_id: int,
        **kwargs,
) -> Optional[Habits]:
    """
    Edit habit
    """
    try:
        habit = await get_habit_by_id(session, habit_id)
        if not habit:
            logger.error(f"Habit {habit_id} not found")
            return None

        allowed_fields = {
            "name",
            "description",
            "frequency",
            "target_streak",
            "reminder_time"
        }

        for key, value in kwargs.items():
            if key in allowed_fields and hasattr(habit, key):
                setattr(habit, key, value)

        await session.commit()
        await session.refresh(habit)
        return habit

    except SQLAlchemyError as e:
        await session.rollback()
        logger.error(f"Error edit habit: {e}")
        return None


async def deactivate_habit(
        session: AsyncSession,
        habit_id: int
) -> bool:
    """
    Soft delete habit
    """

    try:
        habit = await get_habit_by_id(session, habit_id)
        if not habit:
            logger.error(f"Habit {habit_id} not found")
            return False

        habit.is_active = False
        await session.commit()
        return True

    except SQLAlchemyError as e:
        await session.rollback()
        logger.error(f"Error deactivate habit {habit_id}: {e}")
        return False


async def activate_habit(
        session: AsyncSession,
        habit_id: int,
        reset_progress: bool = True
) -> bool:
    """
    Reactivate habit with optional progress reset
    """
    try:
        habit = await get_habit_by_id(session, habit_id)
        if not habit:
            logger.error(f"Habit {habit_id} not found")
            return False

        habit.is_active = True
        habit.status = "active"
        habit.completed_at = None

        await session.execute(
            delete(Checkins)
            .where(
                Checkins.habit_id == habit_id,
                Checkins.date == date.today()
            )
        )

        if reset_progress:
            habit.current_streak = 0
            habit.longest_streak = 0
            habit.target_streak = habit.target_streak

        else:
            habit.target_streak += habit.target_streak

        await session.commit()
        return True

    except SQLAlchemyError as e:
        await session.rollback()
        logger.error(f"Error reactivate habit {habit_id}: {e}")
        return False


async def delete_habit_by_id(
        session: AsyncSession,
        habit_id: int
) -> bool:
    """
    Hard delete habit by ID
    """
    try:

        await session.execute(
            delete(Checkins)
            .where(
                Checkins.habit_id == habit_id
            )
        )

        result = await session.execute(
            delete(Habits)
            .where(
                Habits.id == habit_id
            )
        )
        await session.commit()
        logger.debug(f"Удалена привычка {habit_id}")
        return result.rowcount > 0

    except SQLAlchemyError as e:
        await session.rollback()
        logger.error(f"Error hard delete habit {habit_id}: {e}")
        return False


async def delete_all_habits(
        session: AsyncSession,
        user_id: int
) -> int:
    """
    Delete ALL habits and return count
    """

    try:
        subq = select(Habits.id).where(Habits.user_id == user_id)
        await session.execute(
            delete(Checkins)
            .where(
                Checkins.habit_id.in_(subq)
            )
        )
        result = await session.execute(
            delete(Habits)
            .where(
                Habits.user_id == user_id
            )
        )

        await session.commit()
        logger.debug(f"Удалены все привычки для юзера: {user_id}")
        return result.rowcount

    except SQLAlchemyError as e:
        await session.rollback()
        logger.error(f"Error delete all habits for user {user_id}: {e}")
        return 0


async def get_checkin_by_date(
        session: AsyncSession,
        habit_id: int,
        check_date: Optional[date] = None
) -> Optional[Checkins]:
    """
    Gets a habit marker for a specific date
    """

    try:
        result = await session.execute(
            select(Checkins).where(
                and_(
                    Checkins.habit_id == habit_id,
                    Checkins.date == check_date,
                )
            )
        )
        return result.scalar_one_or_none()

    except SQLAlchemyError as e:
        logger.error(
            f"Error when searching for habit mark {habit_id} on date {check_date}: {e}"
        )
        return None


async def can_create_checkin(
        session: AsyncSession,
        habit_id: int,
        check_date: Optional[date] = None
) -> tuple[bool, Optional[str]]:
    """
    Checks if a habit mark can be created for the specified date
    Returns (can_be_created, error_message)
    """
    habit = await get_habit_by_id(session, habit_id)

    if not habit:
        return False, f"Habit {habit_id} not found"
    if not habit.is_active:
        return False, f"Habit {habit_id} not active"

    existing_checkin = await get_checkin_by_date(session, habit_id, check_date)
    if existing_checkin:
        return False, f"Check for {habit_id} on this date {check_date} already exist"

    return True, None


async def create_checkin_record(
        session: AsyncSession,
        habit_id: int,
        status: str,
        check_date: date,
) -> Optional[Checkins]:
    """
    Creates a mark record in the database
    """
    try:
        new_checkin = Checkins(
            habit_id=habit_id,
            date=check_date,
            status=status,
        )
        session.add(new_checkin)
        await session.commit()
        await session.refresh(new_checkin)
        return new_checkin

    except SQLAlchemyError as e:
        await session.rollback()
        logger.error(
            f"Error when creating a mark record for a habit: {e}"
        )
        return None


async def create_checkin(
        session: AsyncSession,
        habit_id: int,
        status: str = "completed",
        check_date: Optional[date] = None
) -> Optional[Checkins]:
    """
    Creates a habit fulfillment mark (main function-facade)
    """
    if check_date is None:
        check_date = date.today()

    can_create, error_message = await can_create_checkin(session, habit_id, check_date)

    if not can_create:
        logger.error(error_message)
        return None

    return await create_checkin_record(session, habit_id, status, check_date)


async def get_user_habits(
        session: AsyncSession,
        user_id: int,
        only_active: bool = None,
        only_inactive: bool = None,
) -> List[Habits]:
    """
    Get all user habits
    """

    try:
        query = select(Habits).where(Habits.user_id == user_id)

        if only_active is True:
            query = query.where(Habits.is_active == True)
        elif only_inactive is True:
            query = query.where(Habits.is_active == False)

        query = query.order_by(Habits.creation_date.desc())

        result = await session.execute(query)
        return list(result.scalars().all())

    except SQLAlchemyError as e:
        logger.error(
            f"Error getting user {user_id} habits: {e}"
        )
        return []


async def get_habit_checkins(
        session: AsyncSession,
        habit_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        limit: int = 100,
) -> List[Checkins]:
    """
    Get habit checkins for period
    """
    try:
        query = select(Checkins).where(Checkins.habit_id == habit_id)

        if start_date:
            query = query.where(Checkins.date >= start_date)
        if end_date:
            query = query.where(Checkins.date <= end_date)

        query = query.order_by(Checkins.date.desc()).limit(limit)

        result = await session.execute(query)
        return list(result.scalars().all())

    except SQLAlchemyError as e:
        logger.error(
            f"Error getting checkins for habit {habit_id}: {e}"
        )
        return []


async def get_today_checkins(
        session: AsyncSession,
        user_id: int,
) -> List[Checkins]:
    """
    Get today's user checkins
    """
    try:
        today = date.today()

        query = (
            select(Checkins)
            .join(Habits, Checkins.habit_id == Habits.id)
            .where(
                and_(
                    Habits.user_id == user_id,
                    Checkins.date == today,
                    Checkins.status == "completed"
                )
            )
        )

        result = await session.execute(query)
        return list(result.scalars().all())

    except SQLAlchemyError as e:
        logger.error(
            f"Error getting today's checkins for user {user_id}: {e}"
        )
        return []


async def reset_streak(
        session: AsyncSession,
        habit_id: int
) -> bool:
    """
    Reset habit streak
    """
    try:
        habit = await get_habit_by_id(session, habit_id)
        if not habit:
            logger.error(f" Habit {habit_id} not found")
            return False

        habit.current_streak = 0
        await session.commit()
        return True
    except SQLAlchemyError as e:
        await session.rollback()
        logger.error(f"Error resetting streak for habit {habit_id}: {e}")
        return False


async def get_users_with_active_habits(
        session: AsyncSession,
) -> List[User]:
    """
    Get users who have active habits
    """
    try:
        result = await session.execute(
            select(User).distinct()
            .join(Habits, User.id == Habits.user_id)
            .where(Habits.is_active == True)
        )
        return list(result.scalars().all())
    except SQLAlchemyError as e:
        logger.error(f"Error getting users with active habits: {e}")
        return []


async def get_checkin_in_period(
        session: AsyncSession,
        habit_id: int,
        start_date: date,
        end_date: date
) -> bool:
    """
    Check if habit has any checkin in period
    """
    try:
        result = await session.execute(
            select(Checkins)
            .where(
                Checkins.habit_id == habit_id,
                Checkins.date >= start_date,
                Checkins.date <= end_date
            )
            .limit(1)
        )
        return result.scalar_one_or_none() is not None

    except SQLAlchemyError as e:
        logger.error(
            f"Error checking checkins in period: {e}"
        )
        return False


async def mark_habit_as_done(
        session: AsyncSession,
        habit_id: int,
) -> Optional[Habits]:
    """
    Mark habit as completed (when target streak is reached)
    """

    try:
        habit = await get_habit_by_id(session, habit_id)
        if not habit:
            return None

        habit.status = "done"
        habit.completed_at = datetime.now(timezone.utc)

        return habit

    except SQLAlchemyError as e:
        await session.rollback()
        logger.error(f"Error marking habit as completed {habit_id}: {e}")
        return None


async def get_habits_ready_for_done(
        session: AsyncSession
) -> List[Habits]:
    """
    Get all habits that have reached their target streak and are still active
    """

    try:
        result = await session.execute(
            select(Habits)
            .where(
                Habits.status == "active",
                Habits.is_active == True,
                Habits.current_streak >= Habits.target_streak,
                Habits.completed_at.is_(None),
            )
        )
        return list(result.scalars().all())

    except SQLAlchemyError as e:
        logger.error(f"Error getting habits ready for completion: {e}")
        return []


async def get_reminder_time_for_active_habit(
        session: AsyncSession,
        current_time: Optional[time] = None
) -> List[Habits]:
    """
    Gets active habits with reminders for the specified time
    Returns a list of Habits objects
    """
    try:
        stmt = (select(Habits)
        .where(
            and_(
                Habits.reminder_time.isnot(None),
                Habits.is_active == True,
                Habits.status == "active",
                Habits.reminder_time == current_time
            )
        )
        )

        result = await session.execute(stmt)
        return result.scalars().all()

    except SQLAlchemyError as e:
        logger.error(f"Error getting reminder time for active habit: {e}")
        return []
