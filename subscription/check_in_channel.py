from aiogram import Bot
from aiogram.enums import ChatMemberStatus

async def is_user_subscribed(bot: Bot, user_id: int, channel_id: int | str) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=channel_id, user_id=user_id)
        return member.status in [
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.CREATOR
        ]
    except Exception:
        return False