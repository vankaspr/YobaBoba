"""
Handler for command --> /add_habit, /my_habits
Handler for callback --> yes_to_add, all_my_habits
Handler for callback --> checkin: done & chakin: skipped
Handler for callback --> delete_all,
                        archived_habits,
                        edit,
                        soft_delete,
                        hard_delete
"""

from datetime import time
from aiogram.exceptions import TelegramBadRequest

from core.keyboards.menu_keyboard import (
    habits_keyboard, habit_action_keyboard,
    edit_habit_keyboard, confirm_to_soft_delete,
    confirm_to_hard_delete, reactivate_keyboard,
    confirm_to_all_delete, confirm_yes_to_add_new_habit,
    delete_zone_keyboard, my_habits_menu)

from core.keyboards.support_keyboard import (frequency_keyboard,
                                             yes_or_no_keyboard,
                                             remove_notification_keyboard,
                                             skip_or_paste_keyboard, skip_keyboard, timezone_options_keyboard,
                                             request_location_keyboard)
from core.middlewares import logger

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove
from sqlalchemy.ext.asyncio import AsyncSession

from core.filters import BannedUserFilter
from core.services.const import BACK_TO_HABITS_MENU
from core.services.get_timezone import get_timezone_by_coordinates
from core.services.habit_services import process_checkin, HabitFieldValidator

from core.utilities.habit_utils import get_habit_with_validation, generate_habit_text, validate_field

from database.crud import (
    create_new_habit,
    get_user_habits, get_habit_by_id,
    edit_habit, deactivate_habit,
    delete_habit_by_id, activate_habit, delete_all_habits
)

habit_router = Router()
habit_router.message.filter(BannedUserFilter())
habit_router.callback_query.filter(BannedUserFilter())


# -----------------------HANDLERS FOR HABITS---------------------------------------
@habit_router.callback_query(F.data == "menu:habits")
async def show_user_habits(call: CallbackQuery):
    """Show user habits by user id"""
    await call.answer()
    await call.message.answer(
        f"📑 Это ваше основное меню!\n\n"
        f"▶️ В разделе <b>Мои привычки</b> перечень всех ваших текущих привычек. "
        f"Здесь также есть возможность добавить в <i>архив</i> какую-нибудь привычку, которую вы уже передумали выполнять, "
        f"а если вдруг мнение измениться, то её всегда можно восстановить!\n\n"
        f"▶️ В разделе <b>Добавить привычку</b> вы можете начать увлекательное занятие под названием "
        f"✨ <b>дисциплина</b> ✨, добавляйте новые привычки пользуясь этой кнопкой или командой <b>/add_habit</b>.\n\n"
        f"▶️ В разделе <b>Опасная зона</b> вы можете удалить сразу все свои привычки, если у вас будет такое настроение.\n"
        f"Их нельзя будет восстановить, они полностью стираются из нашей базы :).\n\n"
        f"Начальную инструкцию провёл ваш почтенный слуга,\n"
        f"<b>Йоба-Боба Бот 🤖</b>",
        reply_markup=my_habits_menu(),
        parse_mode="HTML"
    )


@habit_router.callback_query(F.data == "delete_zone")
async def show_habit_settings(call: CallbackQuery):
    """Show habits settings"""
    await call.answer()
    logger.info("Кто-то воспользовался опасной зоной")
    await call.message.answer(
        f"Вы хотите удалить все свои привычки?\n\n"
        f"Обратите внимание, что привычки удаляться <b>навсегда</b> и их <b>нельзя</b> будет восстановить, как и ваш прогресс.\n\n"
        f"Если вы всё же уверенны в своих действиях, нажмите соответствующую кнопку:\n",
        reply_markup=delete_zone_keyboard(),
        parse_mode="HTML"
    )


@habit_router.callback_query(F.data == "add_habit")
async def add_new_habit(call: CallbackQuery):
    await call.answer()
    await call.message.answer(
        f"Ура! Давайте добавим новую привычку! ⭐\n",
        reply_markup=confirm_yes_to_add_new_habit(),
        parse_mode="HTML"
    )


# -----------------------STATEMENT---------------------------------------
class HabitStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_description = State()
    waiting_for_frequency = State()
    waiting_for_target_streak = State()
    waiting_for_reminder_time = State()

    waiting_for_timezone_method = State()
    waiting_for_location = State()
    waiting_for_timezone_input = State()
    waiting_for_reminder_time_input = State()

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
        f"Отлично! ⭐\n\n"
        f"<b>Ответьте на ряд вопросов, используя текст или клавиатуру.</b>\n\n"
        f"📝 Введите название привычки:"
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
        "Можно пропустить, отправив 'Пропустить'",
        reply_markup=skip_keyboard()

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
        "Введите одно из значений:",
        reply_markup=frequency_keyboard()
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

    normalize_frequency = HabitFieldValidator.normalize_frequency(frequency)

    await state.update_data(frequency=normalize_frequency)
    await state.set_state(HabitStates.waiting_for_target_streak)
    await message.answer(
        "🎯 Введите целевой стрик (количество дней подряд):\n"
        "Рекомендуется 21-30 дней для формирования привычки",
        reply_markup=ReplyKeyboardRemove()
    )


@habit_router.message(HabitStates.waiting_for_target_streak)
async def process_target_streak(
        message: Message,
        state: FSMContext,
):
    """
    Processing of the target streak
    """

    is_valid, instruction, error = validate_field("target_streak", message.text)
    if not is_valid:
        await message.answer(f"⚠️ {error}\n{instruction}")
        return

    target_streak = int(message.text)

    await state.update_data(target_streak=target_streak)
    await state.set_state(HabitStates.waiting_for_reminder_time)

    await message.answer(
        f"⏰ Хотите установить напоминания?\n\n"
        f"Используйте клавиатуру для дальнейших действий:",
        reply_markup=skip_or_paste_keyboard()
    )


@habit_router.message(HabitStates.waiting_for_reminder_time)
async def process_habit_reminder_time(
        message: Message,
        state: FSMContext,
):
    """
    Reminder time processing
    """

    user_input = message.text.strip().lower()

    if user_input == "пропустить":
        await state.update_data(reminder_time=None, timezone=None)
        await show_habit_confirmation(message, state)

    elif user_input == "⏰ установить время":
        await state.set_state(HabitStates.waiting_for_timezone_method)
        await message.answer(
            f"Чтобы напоминание приходили в ваше локальное время, нам нужно "
            f"уточнить ваш часовой пояс:",
            reply_markup=timezone_options_keyboard()
        )


@habit_router.message(HabitStates.waiting_for_timezone_method)
async def process_user_timezone(
        message: Message,
        state: FSMContext,
):
    """
    Processing the selection of the time zone determination method
    """
    user_input = message.text.strip().lower()

    if user_input == "📍 определить автоматически":
        await state.set_state(HabitStates.waiting_for_location)
        await message.answer(
            "📍 Отлично! Просто отправьте свою геолокацию через Telegram\n\n"
            "Нажмите на скрепку 📎 рядом с полем ввода и выберите \"Location\"\n"
            "Или используйте меню → Отправить → Геолокация\n\n",
            reply_markup=request_location_keyboard()
        )

    elif user_input == "⌨️ ввести вручную":
        await state.set_state(HabitStates.waiting_for_timezone_input)
        await message.answer(
            "🌍 Введите ваш часовой пояс\n\n"
            "Примеры:\n"
            "• Europe/Moscow\n"
            "• America/New_York\n"
            "• Asia/Tokyo\n\n"
        )


@habit_router.message(HabitStates.waiting_for_location, F.location)
async def process_to_timezone(
        message: Message,
        state: FSMContext
):
    """
    Processing of the received geolocation
    """
    location = message.location
    latitude = location.latitude
    longitude = location.longitude

    try:
        timezone_name = await get_timezone_by_coordinates(latitude, longitude)

        if timezone_name:
            await state.update_data(timezone=timezone_name)
            await message.answer(
                f"📍 Отлично! Определен ваш часовой пояс: <b>{timezone_name}</b>\n\n"
                "Это верно? Если да, отправьте 'Да'. Если нет, введите пояс вручную.",
                parse_mode="HTML",
                reply_markup=yes_or_no_keyboard()
            )
            await state.set_state(HabitStates.waiting_for_timezone_input)
        else:
            raise Exception("Не удалось определить часовой пояс")

    except Exception as e:
        logger.error(f"Ошибка определения часового пояса: {e}")
        await message.answer(
            "❌ Не удалось определить часовой пояс по геолокации.\n"
            "Пожалуйста, введите его вручную:",
        )
        await state.set_state(HabitStates.waiting_for_timezone_input)


@habit_router.message(HabitStates.waiting_for_timezone_input)
async def process_to_set_time_reminder(
        message: Message,
        state: FSMContext
):
    """
    Time zone input/confirmation processing
    """
    user_input = message.text.strip()

    if user_input.lower() in ["✅ да", "да"]:
        await state.set_state(HabitStates.waiting_for_reminder_time_input)
        await message.answer(
            "⏰ Теперь введите время напоминания в формате ЧЧ:ММ\n\n"
            "Например: 09:00 или 21:30",
        )

    elif user_input.lower() in ["❌ нет", "нет"]:
        await message.answer(
            "🌍 Введите ваш часовой пояс вручную:\n\n"
            "Примеры:\n"
            "• Europe/Moscow\n"
            "• America/New_York\n"
            "• Asia/Tokyo"
        )

    else:
        try:
            from zoneinfo import ZoneInfo
            ZoneInfo(user_input)

            await state.update_data(timezone=user_input)
            await state.set_state(HabitStates.waiting_for_reminder_time_input)
            await message.answer(
                f"✅ Часовой пояс установлен: {user_input}\n\n"
                "⏰ Теперь введите время напоминания в формате ЧЧ:ММ\n\n"
                "Например: 09:00 или 21:30",
            )

        except Exception as e:
            logger.error(f"Error timezone: {e}")
            await message.answer(
                f"❌ Неверный часовой пояс: {user_input}\n\n"
                "Пожалуйста, введите правильное название:\n"
                "• Europe/Moscow\n• America/New_York\n• Asia/Tokyo",
            )


@habit_router.message(HabitStates.waiting_for_reminder_time_input)
async def process_reminder_time_input(
        message: Message,
        state: FSMContext,
):
    """
    Processing of reminder time entry
    """
    user_input = message.text.strip().lower()

    is_valid, instruction, error = validate_field("reminder_time", user_input)
    if not is_valid:
        await message.answer(f"⚠️ {error}\n{instruction}")
        return

    hours, minutes = map(int, user_input.split(":"))
    reminder_time = time(hours, minutes)
    await state.update_data(reminder_time=reminder_time)

    await show_habit_confirmation(message, state)


async def show_habit_confirmation(
        message: Message,
        state: FSMContext
):
    """
    Show confirmation with habit data
    """
    data = await state.get_data()

    confirmation_text = (
        "📋 Проверьте данные привычки:\n\n"
        f"📝 Название: {data['name']}\n"
        f"📋 Описание: {data.get('description') or 'не указано'}\n"
        f"🔄 Частота: {data['frequency']}\n"
        f"🎯 Целевой стрик: {data['target_streak']} д.\n"
        f"⏰ Напоминание: {data['reminder_time'] or 'не установлено'}\n"
        f"🌍 Часовой пояс: {data.get('timezone') or 'не указан'}\n\n"
        "Всё верно? Отправьте 'да' для подтверждения или 'нет' для отмены:"
    )

    await state.set_state(HabitStates.waiting_for_confirmation)
    await message.answer(confirmation_text, reply_markup=yes_or_no_keyboard())


@habit_router.message(HabitStates.waiting_for_confirmation)
async def process_confirmation(
        message: Message,
        state: FSMContext,
        session: AsyncSession,
):
    """
    Processing the confirmation of habit creation
    """

    response = message.text.lower().strip()

    if response in ["да", "yes", "✅ да", "подтвердить"]:
        data = await state.get_data()

        habit = await create_new_habit(
            session=session,
            user_id=message.from_user.id,
            name=data["name"],
            description=data.get("description"),
            frequency=data["frequency"],
            target_streak=data["target_streak"],
            reminder_time=data.get("reminder_time"),
            timezone_name=data.get("timezone"),
        )

        if habit:
            logger.info("Привычка успешно создана")
            await message.answer(
                "✅ Привычка успешно создана!\n\n"
                f"📝 {habit.name}\n"
                f"🔄 Выполнять: {habit.frequency}\n"
                f"🎯 Цель: {habit.target_streak} д. подряд\n\n"
                "Теперь можно отмечать выполнение каждый день! 💪",
                reply_markup=BACK_TO_HABITS_MENU
            )

        else:
            logger.error("Ошибка при создании привычки")
            await message.answer(
                "❌ Ошибка при создании привычки. Попробуйте позже.",
                reply_markup=BACK_TO_HABITS_MENU
            )
            await state.clear()


    elif response in ["нет", "no", "❌ нет", "отменить"]:
        logger.info("Создание привычки отменено")
        await message.answer(
            "❌ Создание привычки отменено.\n"
            "Если хотите начать заново, используйте /add_habit",
            reply_markup=BACK_TO_HABITS_MENU,
        )
        await state.clear()


# ------------------- SHOW ALL MY ACTIVE HABIT ----------------------------------
@habit_router.message(Command("my_habits"))
@habit_router.callback_query(F.data == "all_my_habits")
async def show_all_active_habit(
        update: Message | CallbackQuery,
        session: AsyncSession,
        state: FSMContext,
):
    """
    Show all active habits
    """
    await state.clear()

    user_id = update.from_user.id

    if isinstance(update, CallbackQuery):
        await update.answer()
        message = update.message
    else:
        message = update

    habits = await get_user_habits(session=session, user_id=user_id, only_active=True)
    if not habits:
        await message.answer("Активных привычек пока нет 😵\n"
                             "Чтобы создать их выполните /add_habit",
                             reply_markup=BACK_TO_HABITS_MENU)
        return

    await message.answer(
        "📬 Вот перечень ваших текущих активных привычек:\n",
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
            reply_markup=BACK_TO_HABITS_MENU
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
            reply_markup=BACK_TO_HABITS_MENU,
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
        reply_markup=BACK_TO_HABITS_MENU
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
        f"Что вы хотите изменить у привычки <b>{habit.name}</b>?",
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

    if field == "frequency":
        await call.message.answer(
            f"Выберите новую частоту для привычки:\n",
            parse_mode="HTML",
            reply_markup=frequency_keyboard()
        )

    elif field == "reminder_time":
        await call.message.answer(
            f"Если вы хотите установить новое время для напоминания,"
            f" отправьте сообщение в формате HH:MM (08:30)\n\n"
            f"Если вы хотите убрать напоминание совсем, то нажмите на соответствующую кнопку ⤵︎ ",
            parse_mode="HTML",
            reply_markup=remove_notification_keyboard()
        )

    else:
        instruction = HabitFieldValidator.get_instruction(field)

        await call.message.answer(
            f"Введите новое значение для поля <b>{user_label}</b>:\n\n{instruction}",
            parse_mode="HTML",
            reply_markup=ReplyKeyboardRemove()
        )

    await call.answer()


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

    if field == "frequency":
        new_value = HabitFieldValidator.normalize_frequency(new_value)

    elif field == "reminder_time":
        new_value = HabitFieldValidator.parse_reminder_time(new_value)

    elif field == "target_streak" and isinstance(new_value, str):
        new_value = int(new_value)

    is_valid, instruction, error_message = validate_field(field, new_value)
    if not is_valid:
        reply_markup = frequency_keyboard() if field == "frequency" else None

        await message.answer(
            f"⚠️ {error_message}\n\n{instruction}",
            parse_mode="HTML",
            reply_markup=reply_markup
        )
        return

    try:
        habit = await edit_habit(session=session, habit_id=habit_id, **{field: new_value})

        if habit:
            user_label = HabitFieldValidator.FIELD_LABELS.get(field, field)
            await message.answer(
                f"✅ Поле <b>{user_label}</b> обновлено!",
                parse_mode="HTML",
                reply_markup=BACK_TO_HABITS_MENU
            )
        else:
            await message.answer(
                "⚠️ Не удалось обновить привычку. Попробуйте ещё раз.",
                reply_markup=BACK_TO_HABITS_MENU
            )

    except Exception as e:
        logger.error(f"Не удалось обновить поле {field} для привычки: {e}")
        await message.answer(
            "⚠️ Ошибка при редактировании привычки.",
            reply_markup=BACK_TO_HABITS_MENU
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
            reply_markup=BACK_TO_HABITS_MENU
        ))

    except Exception as e:
        logger.error(f"Деактивация не удалась: {e}")
        await call.message.edit_text(
            "⚠️ Что-то пошло не так. Попробуйте позже!",
            reply_markup=BACK_TO_HABITS_MENU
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
            reply_markup=BACK_TO_HABITS_MENU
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
            reply_markup=BACK_TO_HABITS_MENU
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
            reply_markup=BACK_TO_HABITS_MENU,
            parse_mode="HTML"
        )
        return

    try:
        await call.message.answer(
            f"✅ Привычка успешно восстановлена!",
            reply_markup=BACK_TO_HABITS_MENU,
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
            reply_markup=BACK_TO_HABITS_MENU
        )

    except Exception as e:
        logger.error(f"Удаление не удалась: {e}")
        await call.message.edit_text(
            "⚠️ Что-то пошло не так. Попробуйте позже!",
            reply_markup=BACK_TO_HABITS_MENU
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
    """
    Take the user ID and save it
    to state for confirmation,
    show the user the number of their habits before deletion
    """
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
        f"У вас 🟢: <b>{len(active_habit)}</b> активных привычек и ⚪: <b>{len(archive_habit)}</b> архивных\n\n"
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
    """
    Delete all user habits from the database
    and show him the number of all deleted ones
    """
    data = await state.get_data()
    user_id = data["user_id"]

    try:
        result = await delete_all_habits(session=session, user_id=user_id)

        await call.answer(
            "Всё удалено!"
        )

        await call.message.answer(
            f"Удалено <b>{result}</b> привычек!",
            reply_markup=BACK_TO_HABITS_MENU,
            parse_mode="HTML"
        )

    except Exception as e:
        logger.error(f"Удаление не получилось: {e}")
        await call.message.answer(
            "Произошла ошибка. Попробуйте позже!",
            reply_markup=BACK_TO_HABITS_MENU
        )
        return

    finally:
        await state.clear()
