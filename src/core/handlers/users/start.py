"""
Handler for command --> /start
Handler for callback --> menu:home
Handler for callback --> /help
"""

from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from aiogram.utils import markdown
from sqlalchemy.ext.asyncio import AsyncSession

from core.keyboards.menu_keyboard import habits_menu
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
    url = "https://i.pinimg.com/736x/a5/06/00/a506000fd2f6d066d2bf42d54699d694.jpg"

    welcome_text = (
        f"💌 Добро пожаловать в гости к <b>Йоба-Боба</b>!\n\n"
        f"Это Бот для создания и отслеживания своих привычек, "
        f"за ручку вести не буду, но кое-чем да помогу в становлении "
        f"лучшей версии себя 🌪️<b>кхем-кхем</b>🌪️\n\n"
        f"Итак, мой дорогой приятель, <b>{message.from_user.full_name}</b>... "
        f"Предлагаю начать изучение способностей Йоба с раздела <b>Меню привычек</b> "
        f"или дернуть за ручку <b>/help</b>.\n\n"
        f"Веселись и балуйся (опционально)! {markdown.hide_link(url)}"
    )

    logger.debug(f"Пользователь {user.username or user.id} добавлен в базу данных.")
    await message.answer(
        welcome_text,
        reply_markup=menu_kb(message.from_user.id),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "menu:home")
async def cmd_back_to_home(
        call: CallbackQuery,
        state: FSMContext
):
    """Return to main menu"""
    await state.clear()
    await call.answer()
    await call.message.answer(
        "Вы вернулись в <b>главное меню</b> 🔙:\n\n",
        reply_markup=menu_kb(call.from_user.id),
        parse_mode="HTML"
    )


@router.message(Command("help"))
async def handle_help(message: Message, state: FSMContext):
    """Help cmd"""
    await state.clear()

    sms = (
        f"Возможности и опции бота:\n\n"
        f"Команда <b>/support</b> пригодится если вы столкнулись "
        f"с какой-то проблемой при взаимодействии с ботом.\n\n"
        f"Команда <b>/habits</b> пригодится для быстрого перехода в меню привычек.\n\n"
        f"Команда <b>/add_habit</b> пригодится, когда вы надумаете добавить первую или новую привычку.\n\n"
        f"Команда <b>/my_habits</b> пригодится, если вам нужно посмотреть список ваших активных привычек"
        f"и здесь же вы сможете проставить маркеры на выполнения каждой из них.\n\n"
        f"Команда <b>/progress</b> пригодиться если вам нужно быстро глянуть свой текущий прогресс.\n\n"

    )
    await message.answer(sms, reply_markup=add_only_back_button(), parse_mode="HTML")


@router.message(Command("habits"))
@router.callback_query(F.data == "menu:main_menu")
async def show_habits_menu(update: Message | CallbackQuery, state: FSMContext):
    """Show habits main menu"""
    await state.clear()

    if isinstance(update, CallbackQuery):
        await update.answer()
        message = update.message

    else:
        message = update

    await message.answer(
        f"💟 Это ваше меню привычек.\n\n"
        f"Здесь вы можете <b>редактировать</b>, <b>добавлять</b> и <b>удалять</b> привычки. "
        f"А также отслеживать ваш <b>прогресс</b> и получать <b>напоминания</b>.\n\n"
        f"Приятного пользования <b>o( ❛ᴗ❛ )o</b>!",
        reply_markup=habits_menu(),
        parse_mode="HTML"
    )
