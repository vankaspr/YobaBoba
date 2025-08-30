from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import admin
from core.middlewares import logger
from core.filters import AdminFilter
from core.services import add_back_to_home_button, add_only_back_button

admin_filter = AdminFilter(admin_ids=[admin])


def menu_kb(user_id) -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Перейти в меню привычек ->", callback_data="menu:main_menu")],
            [InlineKeyboardButton(text="ТехПод ⚙️", callback_data="menu:support")],
        ]
    )

    if admin_filter.check_user_id(user_id):
        logger.info(f"Батя в здании, допаем красную кнопку.")
        menu.inline_keyboard.append(
            [
                InlineKeyboardButton(
                    text="🎀 Админ-панель 🎀", callback_data="admin:admin"
                )
            ]
        )

    return menu


def habits_menu() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Привычки", callback_data="my_habits")],
            [InlineKeyboardButton(text="Прогресс", callback_data="habit_streak")],
            [InlineKeyboardButton(text="Напоминания", callback_data="notifications")],
        ]
    )

    return add_back_to_home_button(menu)


def my_habits_menu() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Редактор привычек", callback_data="habit_settings")],
        ]
    )
    return add_back_to_home_button(menu)


def habit_settings() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Добавить привычку", callback_data="add_habit")],
            [InlineKeyboardButton(text="Редактировать привычку", callback_data="edit_habit")],
            [InlineKeyboardButton(text="Удалить привычку", callback_data="delete_habit")],
        ]
    )
    return add_back_to_home_button(menu)


def confirm_yes_to_add_new_habit() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🟢 Создать привычку", callback_data="yes_to_add")],
        ]
    )
    return add_back_to_home_button(menu, text="← Вернуться к редактору", callback_data="habit_settings")


def confirm_yes_to_edit_habit() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🟢 Выбрать привычку", callback_data="yes_to_edit")],
        ]
    )
    return add_back_to_home_button(menu, text="← Вернуться к редактору", callback_data="habit_settings")

def confirm_yes_to_delete_habit() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🟢 Выбрать привычку", callback_data="yes_to_delete")],
            [InlineKeyboardButton(text="🔴 Удалить все привычки", callback_data="delete_all")]
        ]
    )
    return add_back_to_home_button(menu, text="← Вернуться к редактору", callback_data="habit_settings")

