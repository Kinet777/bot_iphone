from aiogram import Bot, Dispatcher, F
from aiogram.types import BotCommand
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.types import BotCommandScopeDefault, BotCommandScopeChat, BotCommandScopeAllPrivateChats



from config import Config, load_config
from handlers import user_handlers, main_handlers, admin_handlers, other_hanlers
from keyboards.main_menu import set_main_menu
from handlers.main_handlers import admin_ids
from handlers.admin_handlers import storage
from database.db import connect_db, close_db
from database.every_day_check import setup_scheduler


import logging
import asyncio


logger = logging.getLogger(__name__)


async def main():
    logging.basicConfig(
        level=logging.INFO,
        format='%(filename)s:%(lineno)d #%(levelname)-8s '
               '[%(asctime)s] - %(name)s - %(message)s')

    logger.info('Starting bot')

    await connect_db()

    config: Config = load_config()

    bot = Bot(
        token=config.tg_bot.token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher(storage=storage)
    setup_scheduler(bot) 
    #await bot.delete_my_commands(scope=BotCommandScopeChat(chat_id=6221325174))
    await set_main_menu(bot)

    dp.include_router(main_handlers.router)
    dp.include_router(user_handlers.router)
    dp.include_router(admin_handlers.router)
    dp.include_router(other_hanlers.router)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)
    
    await close_db()


if __name__ == '__main__':
    asyncio.run(main())
