from aiogram.filters import BaseFilter
from aiogram.types import Message
from database.queries import get_admin_tags

class AdminFilter(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        admins = await get_admin_tags() 
        return message.from_user.username in admins
