import asyncio
import os
import sys
from pathlib import Path

from config import DB_DIR
from core.scheduler.setup import setup_scheduler
from database import engine, Base
from core.handlers.admin import admin_router, auxiliary_router
from core.handlers.users import (router,
                                 support_router,
                                 habit_router,
                                 noti_router,
                                 progress_router)
from core.middlewares.ban import BanMiddleware

from settings import dp, bot
from core.middlewares import logger

from core.middlewares.db_session_middleware import DBSessionMiddleware
from core.utilities import set_commands


sys.path.insert(0, str(Path(__file__).parent))


async def init_database():
    try:
        async with engine.begin() as conn:
            #await conn.run_sync(Base.metadata.drop_all)
            await conn.run_sync(Base.metadata.create_all)
        logger.info("✅ Таблицы БД успешно созданы/проверены")
    except Exception as e:
        logger.critical(f"❌ Ошибка подключения к БД: {e}")
        raise


async def main():
    await init_database()

    dp.update.middleware(DBSessionMiddleware())
    dp.update.middleware(BanMiddleware())

    dp.include_router(router=router)
    dp.include_router(router=support_router)
    dp.include_router(router=admin_router)
    dp.include_router(router=auxiliary_router)
    dp.include_router(router=habit_router)
    dp.include_router(router=noti_router)
    dp.include_router(router=progress_router)


    await set_commands()
    await bot.delete_webhook(drop_pending_updates=True)

    scheduler = setup_scheduler()
    scheduler.start()
    logger.debug("Схедулер запущен")

    logger.info("✅ Бот успешно запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    logger.info("🔁 Бот запускается...")
    logger.info(f"Путь к БД: {DB_DIR / 'bot.db'}")
    logger.info(f"Файл БД существует: {os.path.exists(DB_DIR / 'bot.db')}")

    try:
        asyncio.run(main())
    except Exception as e:
        logger.error(f"🆘 Ошибка при запуске бота: {e}")
