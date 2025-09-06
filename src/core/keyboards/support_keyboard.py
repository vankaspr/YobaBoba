from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
)

from core.services import add_back_to_home_button


def support_kb():
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Есть ещё проблемы?", callback_data="menu:support"
                )
            ],
        ]
    )
    return add_back_to_home_button(menu)


def skip_or_paste_keyboard() -> ReplyKeyboardMarkup:
    menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="⏰ Установить время")],
            [KeyboardButton(text="Пропустить")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    return menu


def timezone_options_keyboard() -> ReplyKeyboardMarkup:
    menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📍 Определить автоматически")],
            [KeyboardButton(text="⌨️ Ввести вручную")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    return menu


def request_location_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📍 Отправить местоположение", request_location=True)],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def skip_keyboard() -> ReplyKeyboardMarkup:
    menu = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Пропустить")]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    return menu


def frequency_keyboard() -> ReplyKeyboardMarkup:
    menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🕓 Ежедневно")],
            [KeyboardButton(text="📅 Еженедельно")],
            [KeyboardButton(text="🌙 Ежемесячно")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Выберите частоту 👇",
    )
    return menu


def yes_or_no_keyboard() -> ReplyKeyboardMarkup:
    menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✅ Да")],
            [KeyboardButton(text="❌ Нет")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    return menu


def remove_notification_keyboard() -> ReplyKeyboardMarkup:
    menu = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Убрать напоминание 📭")]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )

    return menu


def confirm_to_continue() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Да, продолжаем!", callback_data="_continue:yes"
                )
            ]
        ]
    )

    return add_back_to_home_button(
        menu, "Вернуться в меню привычек", callback_data="menu:habits"
    )


def confirm_to_reactive() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Да, возобновляем!", callback_data="_reactive:yes"
                )
            ]
        ]
    )

    return add_back_to_home_button(
        menu, "Вернуться в меню привычек", callback_data="menu:habits"
    )


def confirm_to_done_delete() -> InlineKeyboardMarkup:
    menu = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Да, удаляем!", callback_data="_delete:yes")]
        ]
    )

    return add_back_to_home_button(
        menu, "↩︎ Вернуться в меню привычек", callback_data="menu:habits"
    )
