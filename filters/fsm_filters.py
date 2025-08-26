import re
from aiogram.filters import BaseFilter
from aiogram.types import Message

class IsValidTelegramGroupLink(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        pattern = r'^https://t\.me/[\w\+\-]+$'
        return bool(re.fullmatch(pattern, message.text))

class IsValidTelegramTag(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        pattern = r'^@[a-zA-Z][a-zA-Z0-9_]{4,31}$'
        return bool(re.fullmatch(pattern, message.text))
