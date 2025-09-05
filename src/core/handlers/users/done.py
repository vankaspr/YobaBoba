from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from core.filters import BannedUserFilter
from core.keyboards.support_keyboard import confirm_to_continue, confirm_to_reactive, confirm_to_done_delete
from core.middlewares import logger
from core.services.const import BACK_TO_HABITS_MENU
from database.crud import activate_habit, delete_habit_by_id

done_router = Router()
done_router.message.filter(BannedUserFilter())
done_router.callback_query.filter(BannedUserFilter())


class DoneStates(StatesGroup):
    waiting_for_continue = State()
    waiting_for_reactive = State()
    waiting_for_done_delete = State()


# -----------------------CONTINUE WITH CURRENT PROGRESS---------------------------------------
@done_router.callback_query(F.data.startswith("done:continue:"))
async def _handle_continue(
        call: CallbackQuery,
        state: FSMContext,
):
    await state.clear()

    habit_id = int(call.data.split(":")[2])

    text = (
        f"Желаете продолжить вашу привычку дальше с сохранением прогресса?"
    )

    await state.update_data(habit_id=habit_id)
    await state.set_state(DoneStates.waiting_for_continue)

    await call.message.answer(
        text,
        reply_markup=confirm_to_continue()
    )


@done_router.callback_query(F.data == "_continue:yes", DoneStates.waiting_for_continue)
async def process_to_continue(
        call: CallbackQuery,
        state: FSMContext,
        session: AsyncSession,
):
    data = await state.get_data()
    habit_id = data.get("habit_id")

    try:
        await activate_habit(session=session, habit_id=habit_id, reset_progress=False)
        await call.answer("Ура! Продолжаем!")
        await call.message.answer(
            "Ваша привычка начнется с того же места, "
            "Если вы хотите изменить что-то в текущей привычке, перейдите в меню привычек, "
            "а затем нажмите на нужную привычку и выберите: <b>редактировать</b>",
            reply_markup=BACK_TO_HABITS_MENU,
            parse_mode="HTML"
        )

    except Exception as e:
        logger.error(f"Ошибка при продолжении привычки {habit_id}: {e}")
        await call.message.answer(
            "Произошла ошибка! Попробуйте позже",
            reply_markup=BACK_TO_HABITS_MENU
        )

    finally:
        await state.clear()


# -----------------------RESTART W/O PROGRESS---------------------------------------
@done_router.callback_query(F.data.startswith("done:reactivate_habit:"))
async def _handle_reactive(
        call: CallbackQuery,
        state: FSMContext
):

    await state.clear()

    habit_id = int(call.data.split(":")[2])

    text = (
        f"Желаете полностью возобновить вашу привычку и начать сначала (прогресс не сохраняется)?"
    )
    await state.update_data(habit_id=habit_id)
    await state.set_state(DoneStates.waiting_for_reactive)

    await call.message.answer(
        text,
        reply_markup=confirm_to_reactive()
    )


@done_router.callback_query(F.data == "_reactive:yes", DoneStates.waiting_for_reactive)
async def process_to_continue(
        call: CallbackQuery,
        state: FSMContext,
        session: AsyncSession,
):
    data = await state.get_data()
    habit_id = data.get("habit_id")

    try:
        await activate_habit(session=session, habit_id=habit_id, reset_progress=True)
        await call.answer("Ура! Стартует сначала!")
        await call.message.answer(
            "Возобновили вашу привычку!\n"
            "Если вы хотите изменить что-то в текущей привычке, перейдите в меню привычек, "
            "а затем нажмите на нужную привычку и выберите: <b>редактировать</b>",
            reply_markup=BACK_TO_HABITS_MENU,
            parse_mode="HTML"
        )

    except Exception as e:
        logger.error(f"Ошибка при возобновлении привычки {habit_id}: {e}")
        await call.message.answer("Произошла ошибка, попробуйте позже!", reply_markup=BACK_TO_HABITS_MENU)

    finally:
        await state.clear()


# -----------------------DONE AND DELETE---------------------------------------
@done_router.callback_query(F.data.startswith("done:delete:"))
async def _handle_delete(
        call: CallbackQuery,
        state: FSMContext,
):
    await state.clear()

    habit_id = int(call.data.split(":")[2])

    text = (
        f"Желаете завершить свою привычку (удалить)?"
    )
    await state.update_data(habit_id=habit_id)
    await state.set_state(DoneStates.waiting_for_done_delete)

    await call.message.answer(
        text,
        reply_markup=confirm_to_done_delete()
    )


@done_router.callback_query(F.data == "_delete:yes", DoneStates.waiting_for_done_delete)
async def process_to_continue(
        call: CallbackQuery,
        state: FSMContext,
        session: AsyncSession,
):
    data = await state.get_data()
    habit_id = data.get("habit_id")

    try:
        await delete_habit_by_id(session=session, habit_id=habit_id)
        await call.answer("Успешно удалено!")
        await call.message.answer(
            "Ваша привычка удалена!\n"
            "Для создания новой привычки обратитесь к команде <b>/add_habit</b>",
            reply_markup=BACK_TO_HABITS_MENU,
            parse_mode="HTML"
        )

    except Exception as e:
        logger.error(f"Ошибка при удалении привычки {habit_id}: {e}")
        await call.message.answer(
            "Произошла ошибка. попробуйте позже!",
            reply_markup=BACK_TO_HABITS_MENU,
            parse_mode="HTML"
        )

    finally:
        await state.clear()
