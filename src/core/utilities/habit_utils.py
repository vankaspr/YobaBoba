from typing import Tuple

from sqlalchemy.ext.asyncio import AsyncSession

from core.middlewares import logger
from core.services.habit_services import HabitFieldValidator
from database.crud import get_habit_by_id
from database.models import Habits


def get_progress_bar(
        done: int,
        total: int,
        length: int = 10,
):
    """Progress bar for habit"""
    if total == 0:
        return "⬜" * length
    filled = int(done / total * length)
    return "🟩" * filled + "⬜" * (length - filled)


def generate_habit_text(habit: Habits, full: bool = True) -> str:
    """Generate habit text (full or short version)"""
    bar = get_progress_bar(habit.current_streak, habit.target_streak)

    base_text = (
        f"📌 <b>{habit.name}</b>\n"
        f"Прогресс: {bar} {habit.current_streak}/{habit.target_streak}\n"
        f"🔥 Рекорд: {habit.longest_streak}"
    )

    if full and habit.description:
        return f"{habit.description or ''}\n\n{base_text}"
    return base_text


async def get_habit_with_validation(
        session: AsyncSession,
        habit_id: int
) -> Habits | None:
    """Get habit by ID with validation"""
    habit = await get_habit_by_id(session=session, habit_id=habit_id)
    if not habit:
        logger.warning("Нет данных об этой привычке или привычка не найдена")
        return None
    return habit


def validate_field(
        field: str,
        value: str
) -> Tuple[bool, str, str]:
    """
    Universal function for validating the habit field
    """
    instruction = HabitFieldValidator.get_instruction(field)
    is_valid, error_message = HabitFieldValidator.validate(field, value)

    return is_valid, instruction, error_message
