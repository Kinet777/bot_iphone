from aiogram import Bot
from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery

from typing import Union
from subscription.check_in_channel import is_user_subscribed
from database.queries import get_channels_dict  # загружаем из БД

class IsSubscribedFilter(BaseFilter):
    async def __call__(self, update: Union[Message, CallbackQuery], bot: Bot) -> bool:
        user_id = update.from_user.id
        channels = await get_channels_dict()

        for channel_name, channel_username in channels.items():
            username_with_at = f"@{channel_username}"
            if not await is_user_subscribed(bot, user_id, username_with_at):
                return False
            
        return True
