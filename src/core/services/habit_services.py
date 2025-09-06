import re
from datetime import time
from typing import Tuple, Optional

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
    try:
        status = "completed" if action == "done" else "skipped"

        habit = await get_habit_by_id(session=session, habit_id=habit_id)
        if not habit:
            return None, "Привычка не найдена"
        if status == "completed":
            habit.current_streak += 1
            habit.longest_streak = max(habit.longest_streak, habit.current_streak)
            logger.info(
                f"Пользователь выполнил привычку habit_id={habit_id}, streak={habit.current_streak}"
            )
        elif status == "skipped":
            if habit.current_streak != 0:
                habit.current_streak = 0
                logger.info(
                    f"Пользователь пропустил привычку habit_id={habit_id}, streak сброшен"
                )
            else:
                logger.info(
                    f"Пользователь пропустил привычку habit_id={habit_id}, streak уже был 0"
                )

        checkin = await create_checkin(
            session=session,
            habit_id=habit_id,
            status=status,
        )

        if not checkin:
            logger.warning(
                f"Не удалось создать checkin для habit_id={habit_id}, action={action}"
            )
            return None, "Произошла ошибка"

        logger.debug(f"Создан checkin для habit_id={habit_id} со статусом {status}")
        return habit, status

    except Exception as e:
        await session.rollback()
        logger.error(f"Ошибка при сохранении checkin для habit_id={habit_id}: {e}")
        return None, "Ошибка при обработке отметки"


class HabitFieldValidator:
    FIELD_LABELS = {
        "name": "✏️ Название",
        "description": "📄 Описание",
        "frequency": "📆 Частота",
        "target_streak": "🎯 Цель",
        "reminder_time": "⏰Напоминание",
    }

    FREQUENCY_MAPPING = {
        "ежедневно": "daily",
        "еженедельно": "weekly",
        "ежемесячно": "monthly",
        "🕓 ежедневно": "daily",
        "📅 еженедельно": "weekly",
        "🌙 ежемесячно": "monthly",
    }

    REMINDING_MAPPING = {"Убрать напоминание 📭": None}

    @classmethod
    def get_instruction(cls, field: str) -> str:
        instructions = {
            "name": "Введите название привычки (например: 'Пить 2л воды 💦').",
            "description": "Введите описание привычки (коротко, 1–2 предложения).",
            "frequency": "Выберите частоту привычки из предложенных вариантов (daily, weekly, monthly)'.",
            "target_streak": "Введите цель по количеству дней подряд (число).",
            "reminder_time": "Введите время напоминания в формате HH:MM (например: 08:30) или нажмите 'Убрать напоминание 📭'.",
        }
        return instructions.get(field, "Введите новое значение:\n")

    @classmethod
    def validate(cls, field: str, value: str) -> Tuple[bool, Optional[str]]:
        """
        Validates the value for the specified field.
        Returns (is_valid, error_message)
        """
        if field == "name":
            if not value.strip():
                return False, "Название не может быть пустым."

        elif field == "frequency":
            lower_value = value.lower()
            if lower_value not in cls.FREQUENCY_MAPPING.keys() and lower_value not in (
                "daily",
                "weekly",
                "monthly",
            ):
                return False, "Пожалуйста, выберите вариант из клавиатуры ниже."

        elif field == "target_streak":
            if not isinstance(value, str) or not value.strip().isdigit():
                return False, "Цель должна быть числом (только цифры)"
            try:
                target = int(value.strip())

                if target <= 0:
                    return False, None

            except ValueError:
                return False, "Цель должна быть числом."

        elif field == "reminder_time":
            if value is None:
                return True, None

            if isinstance(value, time):
                return True, None

            if isinstance(value, str):
                lower_value = value.lower()
                if lower_value in cls.REMINDING_MAPPING:
                    return True, None

            if not re.match(r"^(?:[01]\d|2[0-3]):[0-5]\d$", value):
                return (
                    False,
                    "Неверный формат времени. Используйте HH:MM (00:00–23:59).",
                )

        return True, None

    @classmethod
    def normalize_frequency(cls, value: str) -> str:
        """
        Converts Russian variants to English variants
        """
        lower_value = value.lower()
        return cls.FREQUENCY_MAPPING.get(lower_value, lower_value)

    @classmethod
    def parse_reminder_time(cls, value: str) -> Optional[time]:
        """
        Parses reminder time from string or handles special cases.
        """
        if value is None:
            return None

        if isinstance(value, time):
            return value

        if isinstance(value, str):
            lower_value = value.lower()
            if lower_value in cls.REMINDING_MAPPING:
                return cls.REMINDING_MAPPING[lower_value]

            try:
                hours, minutes = map(int, value.split(":"))
                return time(hour=hours, minute=minutes)
            except (ValueError, AttributeError):
                return None

        return None
