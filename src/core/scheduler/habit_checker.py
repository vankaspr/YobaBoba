from core.middlewares import logger
from core.utilities.action_to_done import send_done_congrats
from database import SessionLocal
from database.crud import get_habits_ready_for_done, mark_habit_as_done


async def check_habit_completion():
    """
    A function to check the completion of habits.
    """
    async with SessionLocal() as session:
        try:
            habits_to_complete = await get_habits_ready_for_done(session)

            for habit in habits_to_complete:
                await mark_habit_as_done(session, habit.id)
                await send_done_congrats(habit)

            await session.commit()

        except Exception as e:
            logger.error(f"Ошибка с чекингом завершенных привычек: {e}")
            await session.rollback()
