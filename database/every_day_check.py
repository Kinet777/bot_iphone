from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError
from database.users import get_all_user_ids, mark_user_dead

# Функция для ежедневной проверки всех пользователей
async def update_user_alive_status(bot: Bot):
    user_ids = await get_all_user_ids()
    for user_id in user_ids:
        try:
            await bot.send_chat_action(user_id, "typing")
        except TelegramForbiddenError:
            await mark_user_dead(user_id)
        except Exception as e:
            print(f"Ошибка при пинге user_id={user_id}: {e}")

def setup_scheduler(bot: Bot):
    scheduler = AsyncIOScheduler(timezone="Europe/Moscow")  # Укажи свой часовой пояс
    scheduler.add_job(update_user_alive_status, "cron", hour=23, minute=55, args=[bot])  # Каждый день в 23:55
    scheduler.start()
