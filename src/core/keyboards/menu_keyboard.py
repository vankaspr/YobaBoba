from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import admin
from core.middlewares import logger
from core.filters import AdminFilter
from core.services import add_back_to_home_button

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