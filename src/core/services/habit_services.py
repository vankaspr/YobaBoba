from sqlalchemy.ext.asyncio import AsyncSession

from core.middlewares import logger
from database.crud import create_checkin, get_habit_by_id
from database.models import Habits


async def process_checkin(
        session: AsyncSession,
        habit_id: int,
        action: str,
) -> tuple[Habits | None, str]:
    """
    Process checkin and return habit with status message
    """
    status = "completed" if action == "done" else "skipped"
    checkin = await create_checkin(
        session=session,
        habit_id=habit_id,
        status=status
    )
    logger.debug(f"Создан checkin для habit_id={habit_id} со статусом {status}")

    if not checkin:
        logger.warning(f"Не удалось создать checkin для habit_id={habit_id}, action={action}")
        return None, "Произошла ошибка"

    habit = await get_habit_by_id(session=session, habit_id=habit_id)

    if status == "completed":
        habit.current_streak +=1
        habit.longest_streak = max(habit.longest_streak, habit.current_streak)
        logger.info(f"Пользователь выполнил привычку habit_id={habit_id}, streak={habit.current_streak}")
    elif status == "skipped":
        if habit.current_streak != 0:
            habit.current_streak = 0
            logger.info(f"Пользователь пропустил привычку habit_id={habit_id}, streak сброшен")
        else:
            logger.info(f"Пользователь пропустил привычку habit_id={habit_id}, streak уже был 0")

    try:
        await session.commit()
    except Exception as e:
        await session.rollback()
        logger.error(f"Ошибка при сохранении checkin для habit_id={habit_id}, status={status}: {e}")
        return None, "Ошибка при сохранении в БД"

    return habit, status