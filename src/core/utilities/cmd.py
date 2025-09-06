from aiogram.types import BotCommand, BotCommandScopeDefault
from settings import bot
from core.middlewares import logger


async def set_commands():
    cmd = [
        BotCommand(command="start", description="hi-message"),
        BotCommand(command="support", description="supporter"),
        BotCommand(command="help", description="commands list"),
        BotCommand(command="habits", description="habits menu"),
        BotCommand(command="add_habit", description="create new habit"),
        BotCommand(command="my_habits", description="show all my habits"),
        BotCommand(command="progress", description="my progress"),
    ]
    logger.info("Устанавливаем команды для бота...")
    await bot.set_my_commands(cmd, BotCommandScopeDefault())
