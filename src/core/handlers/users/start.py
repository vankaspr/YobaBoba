"""
Handler for command --> /start
Handler for callback --> menu:home
Handler for callback --> /help
"""
from pyexpat.errors import messages

from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils import markdown
from sqlalchemy.ext.asyncio import AsyncSession

from core.keyboards.menu_keyboard import (
    habits_menu,
    my_habits_menu,
    habit_settings,
    confirm_yes_to_add_new_habit,
    confirm_yes_to_edit_habit,
    confirm_yes_to_delete_habit
)

from database.crud import get_or_create_user
from core.filters import BannedUserFilter
from core.keyboards import menu_kb
from core.services import add_only_back_button
from core.middlewares import logger

router = Router()
router.message.filter(BannedUserFilter())
router.callback_query.filter(BannedUserFilter())


@router.message(CommandStart())
async def handle_start(message: Message, session: AsyncSession):
    """Main menu"""
    user = await get_or_create_user(session, message.from_user)
    url = "https://i.pinimg.com/736x/28/38/ad/2838ad4b7cc4b7041132844877f38d3c.jpg"
    text = (f"Привет {markdown.hide_link(url)} <b>{message.from_user.full_name}!</b>\n"
            f"Я Йоба Бот, пока ничего не умеющий -_-")

    logger.debug(f"Пользователь {user.username or user.id} добавлен в базу данных.")
    await message.answer(
        text,
        reply_markup=menu_kb(message.from_user.id),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "menu:home")
async def cmd_back_to_home(call: CallbackQuery):
    """Return to main menu"""
    await call.answer()
    logger.info("Вернулись в главное меню.")
    await call.message.edit_text(
        "Вы вернулись в главное меню 🤸🏻", reply_markup=menu_kb(call.from_user.id)
    )


@router.message(Command("help"))
async def handle_help(message: Message):
    """Help cmd"""
    logger.info("Выкатываем список команд")
    sms = (
        f"Возможности и опции бота:\n\n"
        f"Команда <b>/support</b> пригодится если вы столкнулись "
        f"с какой-то проблемой при взаимодействии с ботом.\n\n"
        f"Команда <b>/habits</b> пригодится для быстрого перехода в меню привычек.\n\n"
        f"Команда <b>/add_habit</b> пригодится, когда вы надумаете добавить первую или новую привычку.\n\n"
        f"Команда <b>/my_habits</b> пригодится, если вам нужно посмотреть список ваших активных привычек"
        f"и здесь же вы сможете проставить маркеры на выполнения каждой из них.\n\n"
    )
    await message.answer(sms, reply_markup=add_only_back_button(), parse_mode="HTML")


@router.message(Command("habits"))
@router.callback_query(F.data == "menu:main_menu")
async def show_habits_menu(update: Message | CallbackQuery):
    """Show habits main menu"""
    if isinstance(update, CallbackQuery):
        await update.answer()
        message = update.message

    else:
        message = update

    await message.answer(
        f"Это ваше меню привычек.\n"
        f"Здесь вы можете редактировать, добавлять и удалять привычки.\n"
        f"А также отслеживать ваш прогресс и получать напоминания!\n"
        f"Приятного пользования o( ❛ᴗ❛ )o",
        reply_markup=habits_menu(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "menu:habits")
async def show_user_habits(call: CallbackQuery):
    """Show user habits by user id"""
    await call.answer()
    logger.info("Показываем юзеру его коллекцию привычек")
    await call.message.answer(
        "Ваши привычки:\n",
        reply_markup=my_habits_menu(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "habit_streak")
async def show_user_habit_stats(call: CallbackQuery):
    """Show user habits statistic|progress bar"""
    await call.answer()
    logger.info("Показываем юзеру его статистику/прогресс")
    await call.message.answer(
        "Здесь лежит статистика/прогресс пользователя",
        reply_markup=add_only_back_button(callback_data="menu:main_menu"),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "notifications")
async def show_settings_for_notifications(call: CallbackQuery):
    """Show user settings for notifications"""
    await call.answer()
    logger.info("Возможность поставить уведомление")
    await call.message.answer(
        "Здесь лежит всё касаемо настройки уведомлений",
        reply_markup=add_only_back_button(callback_data="menu:main_menu"),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "habit_settings")
async def show_habit_settings(call: CallbackQuery):
    """Show habits settings"""
    await call.answer()
    logger.info("Показываем редактор привычек")
    await call.message.answer(
        f"Здесь вы можете начать добавлять привычки...",
        reply_markup=habit_settings(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "add_habit")
async def add_new_habit(call: CallbackQuery):
    await call.answer()
    logger.info("add new habit")

    await call.message.answer(
        "Хотите добавить новую привычку?",
        reply_markup=confirm_yes_to_add_new_habit(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "edit_habit")
async def edit_habit(call: CallbackQuery):
    await call.answer()
    logger.info("edit habit")

    await call.message.answer(
        f"Хотите отредактировать привычки?",
        reply_markup=confirm_yes_to_edit_habit(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "delete_habit")
async def delete_habit(call: CallbackQuery):
    await call.answer()
    logger.info("delete habit")

    await call.message.answer(
        "Хотите удалить привычки?",
        reply_markup=confirm_yes_to_delete_habit(),
        parse_mode="HTML"
    )
