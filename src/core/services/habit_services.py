from sqlalchemy.ext.asyncio import AsyncSession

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

    if not checkin:
        return None, "Произошла ошибка"

    habit = await get_habit_by_id(session=session, habit_id=habit_id)

    if status == "completed":
        habit.current_streak +=1
        habit.longest_streak = max(habit.longest_streak, habit.current_streak)
        await session.commit()

    return habit, status