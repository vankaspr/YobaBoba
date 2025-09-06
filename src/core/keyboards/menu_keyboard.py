from typing import List

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import admin
from core.middlewares import logger
from core.filters import AdminFilter
from core.services import add_back_to_home_button
from database.models import Habits


def menu_kb(user_id) -> InlineKeyboardMarkup:

    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🧩 Меню привычек", callback_data="menu:main_menu"
                )
            ],
            [
                InlineKeyboardButton(
                    text="⚙️ Тех. Поддержка", callback_data="menu:support"
                )
            ],
        ]
    )

    admin_filter = AdminFilter(admin_ids=[admin])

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
            [InlineKeyboardButton(text="📬 Привычки", callback_data="menu:habits")],
            [InlineKeyboardButton(text="📈 Прогресс", callback_data="menu:progress")],
        ]
    )

    return add_back_to_home_button(menu)


def my_habits_menu() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🎀 Мои привычки", callback_data="all_my_habits"
                )
            ],
            [
                InlineKeyboardButton(
                    text="📌 Добавить привычку", callback_data="add_habit"
                )
            ],
            [InlineKeyboardButton(text="⚠️ Опасная зона", callback_data="delete_zone")],
        ]
    )
    return add_back_to_home_button(menu)


def delete_zone_keyboard() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Удалить все мои привычки", callback_data="delete_all"
                )
            ],
        ]
    )
    return add_back_to_home_button(menu, callback_data="menu:habits")


def confirm_yes_to_add_new_habit() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🖌️ Создать привычку", callback_data="yes_to_add"
                )
            ],
        ]
    )
    return add_back_to_home_button(
        menu, text="← Вернуться к редактору", callback_data="menu:habits"
    )


def habits_keyboard(
    habits: List[Habits], archived: bool = False, show_archived_button: bool = True
) -> InlineKeyboardMarkup:
    keyboard = []

    for habit in habits:
        keyboard.append(
            [
                InlineKeyboardButton(
                    text=habit.name,
                    callback_data=f"{'archived' if archived else 'habit'}:{habit.id}",
                )
            ]
        )
    if not archived and show_archived_button:
        keyboard.append(
            [
                InlineKeyboardButton(
                    text="📦 Архивные привычки", callback_data="archived_habits"
                )
            ]
        )

    keyboard.append([InlineKeyboardButton(text="← Назад", callback_data="menu:habits")])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def habit_action_keyboard(habit_id: int) -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Выполнено", callback_data=f"checkin:done:{habit_id}"
                ),
                InlineKeyboardButton(
                    text="⏭ Пропустить", callback_data=f"checkin:skipped:{habit_id}"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="✏️ Редактировать", callback_data=f"edit:{habit_id}"
                ),
                InlineKeyboardButton(
                    text="🚫 Деактивировать", callback_data=f"soft_delete:{habit_id}"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="❌ Удалить навсегда", callback_data=f"hard_delete:{habit_id}"
                )
            ],
        ]
    )
    return add_back_to_home_button(menu, callback_data="menu:habits")


def edit_habit_keyboard(habit_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✏️ Название", callback_data=f"edit_field:name:{habit_id}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="📄 Описание",
                    callback_data=f"edit_field:description:{habit_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="📆 Частота", callback_data=f"edit_field:frequency:{habit_id}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🎯 Цель", callback_data=f"edit_field:target_streak:{habit_id}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="⏰ Напоминание",
                    callback_data=f"edit_field:reminder_time:{habit_id}",
                )
            ],
            [InlineKeyboardButton(text="← Назад", callback_data=f"habit:{habit_id}")],
        ]
    )


def confirm_to_soft_delete():
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⚠️ Деактивировать", callback_data="soft:confirm_to_delete"
                )
            ]
        ]
    )

    return add_back_to_home_button(menu, callback_data="menu:habits")


def confirm_to_hard_delete():
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📛 Удалить", callback_data="hard:confirm_to_delete"
                )
            ]
        ]
    )

    return add_back_to_home_button(menu, callback_data="menu:habits")


def reactivate_keyboard(habit_id):
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="♻️ Восстановить", callback_data=f"reactivate_habit:{habit_id}"
                )
            ]
        ]
    )

    return add_back_to_home_button(menu, callback_data="menu:habits")


def confirm_to_all_delete():
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📛 Удалить", callback_data="all:confirm_to_delete"
                )
            ]
        ]
    )
    return add_back_to_home_button(menu, callback_data="menu:habits")


def my_progress_keyboard() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Мой прогресс", callback_data="progress:all_stats"
                )
            ]
        ]
    )
    return add_back_to_home_button(menu, callback_data="menu:habits")
