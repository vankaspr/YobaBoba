"""
Handler for command --> /add_habit, /my_habits ✅
Handler for callback --> yes_to_add, all_my_habits ✅
Handler for callback --> checkin: done & chakin: skipped ✅
Handler for callback --> delete_all,
                        archived_habits, ✅
                        edit, ✅
                        soft_delete, ✅
                        hard_delete ✅
"""

from datetime import time
from aiogram.exceptions import TelegramBadRequest

from core.keyboards.menu_keyboard import (
    habits_keyboard, habit_action_keyboard,
    edit_habit_keyboard, confirm_to_soft_delete,
    confirm_to_hard_delete, reactivate_keyboard, confirm_to_all_delete
)
from core.middlewares import logger

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from core.filters import BannedUserFilter
from core.services import add_only_back_button
from core.services.habit_services import process_checkin, HabitFieldValidator

from core.utilities.habit_utils import get_habit_with_validation, generate_habit_text, validate_field

from database.crud import (
    create_new_habit,
    get_user_habits, get_habit_by_id,
    edit_habit, deactivate_habit,
    delete_habit_by_id, activate_habit, get_user_by_id, delete_all_habits
)

habit_router = Router()
habit_router.message.filter(BannedUserFilter())
habit_router.callback_query.filter(BannedUserFilter())


class HabitStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_description = State()
    waiting_for_frequency = State()
    waiting_for_target_streak = State()
    waiting_for_reminder_time = State()
    waiting_for_confirmation = State()
    waiting_new_value = State()
    waiting_for_confirm_to_soft_delete = State()
    waiting_for_confirm_to_hard_delete = State()
    waiting_for_confirm_to_all_delete = State()


# -----------------------ADD NEW HABIT PROCESS---------------------------------------
@habit_router.message(Command("add_habit"))
@habit_router.callback_query(F.data == "yes_to_add")
async def request_to_add_new_habit(
        update: Message | CallbackQuery,
        state: FSMContext,
):
    """
    Request to add new habit
    """
    await state.clear()
    await state.set_state(HabitStates.waiting_for_name)

    if isinstance(update, CallbackQuery):
        await update.answer()
        message = update.message

    else:
        message = update

    await message.answer(
        "Отлично! Давайте создадим новую привычку.\n\n"
        "📝 Введите название привычки:"
    )


@habit_router.message(HabitStates.waiting_for_name)
async def process_habit_name(
        message: Message,
        state: FSMContext
):
    """
    Handling the name of the habit
    """
    is_valid, instruction, error = validate_field("name", message.text)
    if not is_valid:
        await message.answer(f"⚠️ {error}\n{instruction}")
        return

    await state.update_data(name=message.text)
    await state.set_state(HabitStates.waiting_for_description)
    await message.answer(
        "📋 Теперь введите описание привычки (необязательно):\n"
        "Можно пропустить, отправив 'пропустить'"
    )


@habit_router.message(HabitStates.waiting_for_description)
async def process_habit_description(
        message: Message,
        state: FSMContext
):
    """
    Processing of the habit description
    """
    description = message.text if message.text.lower() != "пропустить" else None

    is_valid, instruction, error = validate_field("description", message.text)
    if not is_valid:
        await message.answer(f"⚠️ {error}\n{instruction}")
        return

    await state.update_data(description=description)
    await state.set_state(HabitStates.waiting_for_frequency)

    await message.answer(
        "🔄 Выберите частоту выполнения привычки:\n\n"
        "• daily - каждый день\n"
        "• weekly - раз в неделю\n"
        "• monthly - раз в месяц\n\n"
        "Введите одно из значений:"
    )


@habit_router.message(HabitStates.waiting_for_frequency)
async def process_habit_frequency(
        message: Message,
        state: FSMContext,
):
    """
    Processing the frequency of execution
    """
    frequency = message.text.lower().strip()

    is_valid, instruction, error = validate_field("frequency", message.text)
    if not is_valid:
        await message.answer(f"⚠️ {error}\n{instruction}")
        return

    await state.update_data(frequency=frequency)
    await state.set_state(HabitStates.waiting_for_target_streak)
    await message.answer(
        "🎯 Введите целевой стрик (количество дней подряд):\n"
        "Рекомендуется 21-30 дней для формирования привычки"
    )


@habit_router.message(HabitStates.waiting_for_target_streak)
async def process_target_streak(
        message: Message,
        state: FSMContext,
):
    """
    Processing of the target streak
    """
    target_streak = int(message.text)

    is_valid, instruction, error = validate_field("target_streak", message.text)
    if not is_valid:
        await message.answer(f"⚠️ {error}\n{instruction}")
        return

    await state.update_data(target_streak=target_streak)
    await state.set_state(HabitStates.waiting_for_reminder_time)

    await message.answer(
        "⏰ Хотите установить время напоминания?\n\n"
        "Введите время в формате ЧЧ:ММ (например, 09:00)\n"
        "Или отправьте 'пропустить' чтобы не устанавливать напоминание"
    )


@habit_router.message(HabitStates.waiting_for_reminder_time)
async def process_habit_reminder_time(
        message: Message,
        state: FSMContext,
):
    """
    Reminder time processing
    """
    if message.text.lower() == "пропустить":
        reminder_time = None
    else:
        is_valid, instruction, error = validate_field("reminder_time", message.text)
        if not is_valid:
            await message.answer(f"⚠️ {error}\n{instruction}")
            return

        hours, minutes = map(int, message.text.split(':'))
        reminder_time = time(hours, minutes)

    await state.update_data(reminder_time=reminder_time)

    data = await state.get_data()

    confirmation_text = (
        "📋 Проверьте данные привычки:\n\n"
        f"📝 Название: {data['name']}\n"
        f"📋 Описание: {data.get('description', 'не указано')}\n"
        f"🔄 Частота: {data['frequency']}\n"
        f"🎯 Целевой стрик: {data['target_streak']} дней\n"
        f"⏰ Напоминание: {data['reminder_time'] or 'не установлено'}\n\n"
        "Всё верно? Отправьте 'да' для подтверждения или 'нет' для отмены:"
    )

    await state.set_state(HabitStates.waiting_for_confirmation)
    await message.answer(confirmation_text)


@habit_router.message(HabitStates.waiting_for_confirmation)
async def process_confirmation(
        message: Message,
        state: FSMContext,
        session: AsyncSession,
):
    """
    Processing the confirmation of habit creation
    """

    response = message.text.lower()

    if response == "да":
        data = await state.get_data()

        habit = await create_new_habit(
            session=session,
            user_id=message.from_user.id,
            name=data["name"],
            description=data.get("description"),
            frequency=data["frequency"],
            target_streak=data["target_streak"],
            reminder_time=data.get("reminder_time")
        )

        if habit:
            logger.info("Привычка успешно создана")
            await message.answer(
                "✅ Привычка успешно создана!\n\n"
                f"📝 {habit.name}\n"
                f"🔄 Выполнять: {habit.frequency}\n"
                f"🎯 Цель: {habit.target_streak} дней подряд\n\n"
                "Теперь можно отмечать выполнение каждый день! 💪",
                reply_markup=add_only_back_button(callback_data="menu:habits")
            )

        else:
            logger.error("Ошибка при создании привычки")
            await message.answer(
                "❌ Ошибка при создании привычки. Попробуйте позже."
            )
            await state.clear()

    elif response == "нет":
        logger.info("Создание привычки отменено")
        await message.answer(
            "❌ Создание привычки отменено.\n"
            "Если хотите начать заново, используйте /add_habit"
        )
        await state.clear()

    else:
        await message.answer(
            "Пожалуйста, ответьте 'да' для подтверждения или 'нет' для отмены:"
        )


# ------------------- SHOW ALL MY ACTIVE HABIT ----------------------------------
@habit_router.message(Command("my_habits"))
@habit_router.callback_query(F.data == "all_my_habits")
async def show_all_active_habit(
        update: Message | CallbackQuery,
        session: AsyncSession,
):
    """
    Show all active habits
    """
    user_id = update.from_user.id

    if isinstance(update, CallbackQuery):
        await update.answer()
        message = update.message
    else:
        message = update

    habits = await get_user_habits(session=session, user_id=user_id, only_active=True)
    if not habits:
        await message.answer("Активных привычек нет.\n"
                             "Чтобы создать их выполните /add_habit",
                             reply_markup=add_only_back_button(callback_data="menu:habits"))
        return

    await message.answer(
        "Ваши активные привычки:",
        reply_markup=habits_keyboard(habits)
    )


@habit_router.callback_query(F.data.startswith("habit:"))
async def show_habit_info(
        call: CallbackQuery,
        session: AsyncSession,
):
    """
    Show habit info by habit ID
    """
    habit_id = int(call.data.split(":")[1])
    habit = await get_habit_with_validation(session=session, habit_id=habit_id)

    if not habit:
        await call.message.answer(
            "Привычка не найдена",
            reply_markup=add_only_back_button(callback_data="menu:habits")
        )
        return

    text = generate_habit_text(habit)

    await call.message.answer(
        text,
        reply_markup=habit_action_keyboard(habit_id)
    )


@habit_router.callback_query(F.data.startswith("checkin:"))
async def handle_checkin(
        call: CallbackQuery,
        session: AsyncSession,
):
    """
    Check habit by habit ID
    """
    _, action, habit_id = call.data.split(":")
    habit_id = int(habit_id)

    habit, status = await process_checkin(session=session, habit_id=habit_id, action=action)

    if not habit:
        logger.debug("Ошибка отметки")
        await call.message.answer(
            "Возможно вы пытались отметить привычку второй раз, а так нельзя. "
            "Если вы уверенны в другой причине, напишите в поддержку 🫴 <b>/support</b>.",
            reply_markup=add_only_back_button(callback_data="menu:habits"),
            parse_mode="HTML"
        )
        return

    status_message = "✅ Отметка сохранена!" if status == "completed" else "⏭ Пропуск сохранён"
    popup_message = "✅ Записано!" if status == "completed" else "⏭ Пропуск!"
    new_text = f"{generate_habit_text(habit, full=False)}\n\n<i>{status_message}</i>"

    try:
        await call.message.edit_text(
            new_text,
            reply_markup=habit_action_keyboard(habit_id=habit.id),
            parse_mode="HTML"
        )
    except TelegramBadRequest as e:
        logger.error("Телеграм не может обработать эти сообщения")
        if "message is not modified" in str(e):
            pass
        else:
            raise

    await call.answer(
        popup_message,
        reply_markup=add_only_back_button(callback_data="menu:habits")
    )


# -----------------------------EDITING HABIT--------------------------------------


@habit_router.callback_query(F.data.startswith("edit:"))
async def edit_habit_handler(
        call: CallbackQuery,
        session: AsyncSession,
):
    """
     Handler to call the edit menu of a specific habit.
    Opens a keyboard for selecting which field to change.
    """
    habit_id = int(call.data.split(":")[1])
    habit = await get_habit_by_id(session, habit_id)

    if not habit:
        logger.warning("Habit not found")
        await call.answer("Такой привычки не существует или она где-то потерялась", show_alert=True)
        return

    await call.message.edit_text(
        f"Что вы хотите изменить у привычки <b>{habit.name.upper()}</b>?",
        reply_markup=edit_habit_keyboard(habit_id),
        parse_mode="HTML"
    )

    await call.answer()


@habit_router.callback_query(F.data.startswith("edit_field:"))
async def edit_field_handler(
        call: CallbackQuery,
        state: FSMContext,
):
    """
    Handler for selecting a specific field for editing.
    Saves habit_id and field to state, puts it into pending new value.
    """
    _, field, habit_id = call.data.split(":")
    await state.update_data(habit_id=int(habit_id), field=field)

    await state.set_state(HabitStates.waiting_new_value)

    user_label = HabitFieldValidator.FIELD_LABELS.get(field, field)

    await call.message.answer(
        f"Введите новое значение для поля <b>{user_label.upper()}</b>:\n",
        parse_mode="HTML"
    )


@habit_router.message(HabitStates.waiting_new_value)
async def process_new_value(
        message: Message,
        state: FSMContext,
        session: AsyncSession,
):
    """
    Handler of accepting a new value from the user.
    After input, updates the habit in the database and reports success.
    """

    data = await state.get_data()
    habit_id = data["habit_id"]
    field = data["field"]
    new_value = message.text

    is_valid, instruction, error_message = validate_field(field, new_value)
    if not is_valid:
        await message.answer(
            f"⚠️ {error_message}\n\n{instruction}",
            parse_mode="HTML"
        )
        return

    try:
        habit = await edit_habit(session=session, habit_id=habit_id, **{field: new_value})

        if habit:
            user_label = HabitFieldValidator.FIELD_LABELS.get(field, field)
            await message.answer(
                f"✅ Поле <b>{user_label}</b> обновлено!",
                parse_mode="HTML",
                reply_markup=add_only_back_button(callback_data="menu:habits")
            )
        else:
            await message.answer(
                "⚠️ Не удалось обновить привычку. Попробуйте ещё раз.",
                reply_markup=add_only_back_button(callback_data="menu:habits")
            )

    except Exception as e:
        logger.error(f"Не удалось обновить поле {field} для привычки: {e}")
        await message.answer(
            "⚠️ Ошибка при редактировании привычки."
        )
        return

    finally:
        await state.clear()


# ---------------------------- SOFT DELETE ----------------------------------------
@habit_router.callback_query(F.data.startswith("soft_delete:"))
async def deactivate_habit_handle(
        call: CallbackQuery,
        session: AsyncSession,
        state: FSMContext,

):
    """
    Takes the ID of the habit and stores it in
    a state for confirmation of deactivation by the user
    """

    habit_id = int(call.data.split(":")[1])
    habit = await get_habit_by_id(session, habit_id)

    if not habit:
        logger.warning("Habit not found")
        await call.answer("Такой привычки не существует или она где-то потерялась", show_alert=True)
        return

    await state.set_state(HabitStates.waiting_for_confirm_to_soft_delete)
    await state.update_data(habit_id=habit.id)

    await call.message.edit_text(
        f"Деактивировать привычку <b>{habit.name}</b>?\n"
        f"Её всегда можно будет восстановить в разделе <b>архивных привычек</b>.",
        parse_mode="HTML",
        reply_markup=confirm_to_soft_delete()

    )


@habit_router.callback_query(F.data.startswith("soft:"), HabitStates.waiting_for_confirm_to_soft_delete)
async def process_soft_delete(
        call: CallbackQuery,
        session: AsyncSession,
        state: FSMContext,
):
    """
    Deactivates habit by ID using it from state
    """
    data = await state.get_data()
    habit_id = data["habit_id"]

    try:
        await deactivate_habit(session=session, habit_id=habit_id)

        await (call.message.edit_text(
            "✅ Деактивация прошла успешно.",
            reply_markup=add_only_back_button(callback_data="menu:habits")
        ))

    except Exception as e:
        logger.error(f"Деактивация не удалась: {e}")
        await call.message.edit_text(
            "⚠️ Что-то пошло не так. Попробуйте позже!",
            reply_markup=add_only_back_button(callback_data="menu:habits")
        )
        return

    finally:
        await state.clear()


# ---------------------------- ARCHIVE----------------------------------------
@habit_router.message(Command("my_archive_habits"))
@habit_router.callback_query(F.data == "archived_habits")
async def show_archive_habits(
        update: Message | CallbackQuery,
        session: AsyncSession,
):
    """
    Show all NOT active habits
    """

    user_id = update.from_user.id

    if isinstance(update, CallbackQuery):
        await update.answer()
        message = update.message
    else:
        message = update

    habits = await get_user_habits(session, user_id, only_inactive=True)
    if not habits:
        await message.answer(
            "В архиве пусто 📦 \n",
            reply_markup=add_only_back_button(callback_data="menu:habits")
        )
        return

    await message.answer(
        "Ваши архивные привычки:",
        reply_markup=habits_keyboard(habits, archived=True, show_archived_button=False)
    )


@habit_router.callback_query(F.data.startswith("archived:"))
async def show_inactive_habit_info(
        call: CallbackQuery,
        session: AsyncSession,
):
    """
    Show inactive habit info by habit ID
    """

    habit_id = int(call.data.split(":")[1])
    habit = await get_habit_with_validation(session=session, habit_id=habit_id)

    if not habit:
        await call.message.answer(
            "Привычка не найдена",
            reply_markup=add_only_back_button(callback_data="menu:habits")
        )
        return

    text = generate_habit_text(habit)

    await call.message.answer(
        text,
        reply_markup=reactivate_keyboard(habit_id)
    )


@habit_router.callback_query(F.data.startswith("reactivate_habit"))
async def process_to_reactivate(
        call: CallbackQuery,
        session: AsyncSession
):
    """
    Reactivate habit by ID
    """
    _, habit_id = call.data.split(":")
    habit_id = int(habit_id)

    habit = await activate_habit(session, habit_id)

    if not habit:
        logger.debug("Ошибка активации")
        await call.message.answer(
            f"Очередная неприятность, наберитесь терпения.",
            reply_markup=add_only_back_button(callback_data="menu:habits"),
            parse_mode="HTML"
        )
        return

    try:
        await call.message.answer(
            f"✅ Привычка успешно восстановлена!",
            reply_markup=add_only_back_button(callback_data="all_my_habits"),
            parse_mode="HTML"
        )

    except TelegramBadRequest as e:
        logger.error("Телеграм не может обработать эти сообщения")
        if "message is not modified" in str(e):
            pass
        else:
            raise

    await call.answer("✅ Успешно восстановлено!")


# ---------------------------- HARD DELETE ----------------------------------------
@habit_router.callback_query(F.data.startswith("hard_delete:"))
async def delete_habit_handle(
        call: CallbackQuery,
        session: AsyncSession,
        state: FSMContext,
):
    """
    Takes the habit ID and saves it to a state to confirm deletion
    """
    habit_id = int(call.data.split(":")[1])
    habit = await get_habit_by_id(session, habit_id)

    if not habit:
        logger.warning("Habit not found")
        await call.answer("Такой привычки не существует или она где-то потерялась", show_alert=True)
        return

    await state.set_state(HabitStates.waiting_for_confirm_to_hard_delete)
    await state.update_data(habit_id=habit.id)

    await call.message.edit_text(
        f"Вы уверены, что хотите навсегда удалить <b>{habit.name}</b>?\n"
        f"Эту привычку нельзя будет восстановить.",
        parse_mode="HTML",
        reply_markup=confirm_to_hard_delete()

    )


@habit_router.callback_query(F.data.startswith("hard:"), HabitStates.waiting_for_confirm_to_hard_delete)
async def process_hard_delete(
        call: CallbackQuery,
        state: FSMContext,
        session: AsyncSession,
):
    """
    Removes the habit irrevocably
    """
    data = await state.get_data()
    habit_id = data["habit_id"]

    try:
        await delete_habit_by_id(session=session, habit_id=habit_id)

        await call.message.edit_text(
            "✅ Удаление прошло успешно.",
            reply_markup=add_only_back_button(callback_data="menu:habits")
        )

    except Exception as e:
        logger.error(f"Удаление не удалась: {e}")
        await call.message.edit_text(
            "⚠️ Что-то пошло не так. Попробуйте позже!",
            reply_markup=add_only_back_button(callback_data="menu:habits")
        )
        return

    finally:
        await state.clear()


# -------------------------------- DELETE ALL HABITS--------------------------------
@habit_router.callback_query(F.data == "delete_all")
async def delete_all_habits_handler(
        call: CallbackQuery,
        session: AsyncSession,
        state: FSMContext,
):
    user_id = call.from_user.id

    active_habit = await get_user_habits(
        session=session,
        user_id=user_id,
        only_active=True
    )

    archive_habit = await get_user_habits(
        session=session,
        user_id=user_id,
        only_inactive=True
    )

    await state.set_state(HabitStates.waiting_for_confirm_to_all_delete)
    await state.update_data(user_id=user_id)

    text = (
        f"У вас <b>{len(active_habit)}</b> активных привычек и <b>{len(archive_habit)}</b> архивных\n\n"
        f"Вы уверены, что хотите удалить все свои привычки?\n"
        f"Их нельзя будет восстановить."
    )

    await call.message.answer(
        text,
        reply_markup=confirm_to_all_delete(),
        parse_mode="HTML"
    )

@habit_router.callback_query(F.data.startswith("all:"))
async def process_delete_all_habits(
        call: CallbackQuery,
        session: AsyncSession,
        state: FSMContext
):
    data = await state.get_data()
    user_id = data["user_id"]

    try:
        result = await delete_all_habits(session=session, user_id=user_id)

        await call.answer(
            "Всё удалено!"
        )

        await call.message.answer(
            f"Удалено <b>{result}</b> привычек!",
            reply_markup=add_only_back_button(callback_data="menu:habits"),
            parse_mode="HTML"
        )

    except Exception as e:
        logger.error(f"Удаление не получилось: {e}")
        await call.message.answer(
            "Произошла ошибка. Попробуйте позже!",
            reply_markup=add_only_back_button(callback_data="menu:habits")
        )
        return

    finally:
        await state.clear()
