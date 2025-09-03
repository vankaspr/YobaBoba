from sqlalchemy.ext.asyncio import AsyncSession
from database.crud import get_user_habits, get_today_checkins


async def generate_user_progress_report(
        session: AsyncSession,
        user_id: int
) -> str:
    """
    Generates an overall report of the user's progress (only active habits)
    """
    habits = await get_user_habits(session=session, user_id=user_id, only_active=True)
    total_habits = len(habits)

    today_checkins = await get_today_checkins(session=session, user_id=user_id)
    completed_today = len(today_checkins)


    total_streak = sum(habit.current_streak for habit in habits)
    total_target = sum(habit.target_streak for habit in habits)

    progress_percentage = (total_streak / total_target * 100) if total_target > 0 else 0

    longest_streak = max([habit.longest_streak for habit in habits] or [0])
    powerful_habit = max(habits, key=lambda x: x.current_streak).name if habits else "Нет"

    text = (
        f"📊<b>Ваш текущий прогресс:</b>\n\n"
        f"• 🎯Активных привычек: {total_habits}\n"
        f"• ✅ Выполнено сегодня: {completed_today}\n"
        f"• 🔥Общий страйк: {total_streak}\n"
        f"• 📈Общий прогресс: {progress_percentage:.1f}%\n\n"
        f"• 🏆Самая длинная серия: {longest_streak}\n"
        f"• 💪Самая выдающаяся привычка: {powerful_habit}\n"
    )

    return text

