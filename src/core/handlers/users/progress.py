from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from core.filters import BannedUserFilter
from core.keyboards.menu_keyboard import my_progress_keyboard
from core.services.const import BACK_TO_HABITS_MENU
from core.services.progress_services import generate_user_progress_report

progress_router = Router()
progress_router.message.filter(BannedUserFilter())
progress_router.callback_query.filter(BannedUserFilter())


@progress_router.callback_query(F.data == "menu:progress")
async def show_user_habit_stats(call: CallbackQuery):
    """Show user habits statistic|progress bar"""
    await call.answer()
    await call.message.answer(
        f"📑 Здесь хранится ваш общий прогресс!\n"
        f"Нажмите на <b>Мой прогресс</b> и узнайте его:",
        reply_markup=my_progress_keyboard(),
        parse_mode="HTML"
    )


@progress_router.message(Command("progress"))
@progress_router.callback_query(F.data == "progress:all_stats")
async def process_user_progress_by_id(
        update: CallbackQuery | Message,
        session: AsyncSession,
        state: FSMContext,
):
    """
    Take the user ID from their update and if it's a command,
    it processes it as a command, and if it's a call,
    it processes it as a call,
    at the end we send the user their progress
    """

    await state.clear()

    user_id = update.from_user.id
    progress = await generate_user_progress_report(session=session, user_id=user_id)

    if isinstance(update, CallbackQuery):
        await update.answer()
        message = update.message

    else:
        message = update

    await message.answer(
        progress,
        reply_markup=BACK_TO_HABITS_MENU,
        parse_mode="HTML"
    )
