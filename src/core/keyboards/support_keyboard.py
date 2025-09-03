from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton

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


def skip_keyboard() -> ReplyKeyboardMarkup:
    menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Пропустить")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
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
        input_field_placeholder="Выберите частоту 👇"
    )
    return menu

def yes_or_no_keyboard() -> ReplyKeyboardMarkup:
    menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✅ Да")],
            [KeyboardButton(text="❌ Нет")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    return menu
