from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import CallbackQuery

from core.filters import BannedUserFilter
from core.keyboards.support_keyboard import confirm_to_continue, confirm_to_reactive, confirm_to_done_delete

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
    text = (
        f"Желаете продолжить вашу привычку дальше с сохранением прогресса?"
    )
    # забрать отсюда айди привычку и полоить в стате
    await state.set_state(DoneStates.waiting_for_continue)

    await call.message.answer(
        text,
        reply_markup=confirm_to_continue()
    )


@done_router.callback_query(F.data == "_continue:yes", DoneStates.waiting_for_continue)
async def process_to_continue():
    pass


# -----------------------RESTART W/O PROGRESS---------------------------------------
@done_router.callback_query(F.data.startswith("done:reactivate_habit:"))
async def _handle_reactive(
        call: CallbackQuery,
        state: FSMContext
):
    text = (
        f"Желаете полностью возобновить вашу привычку и начать сначала (прогресс не сохраняется)?"
    )
    # забрать отсюда айди привычку и полоить в стате
    await state.set_state(DoneStates.waiting_for_reactive)

    await call.message.answer(
        text,
        reply_markup=confirm_to_reactive()
    )


@done_router.callback_query(F.data == "_reactive:yes", DoneStates.waiting_for_reactive)
async def process_to_continue():
    pass


# -----------------------DONE AND DELETE---------------------------------------
@done_router.callback_query(F.data.startswith("done:delete:"))
async def _handle_delete(
        call: CallbackQuery,
        state: FSMContext,
):
    text = (
        f"Желаете завершить свою привычку (удалить)?"
    )
    # забрать отсюда айди привычку и полоить в стате
    await state.set_state(DoneStates.waiting_for_done_delete)

    await call.message.answer(
        text,
        reply_markup=confirm_to_done_delete()
    )


@done_router.callback_query(F.data == "_delete:yes", DoneStates.waiting_for_done_delete)
async def process_to_continue():
    pass
