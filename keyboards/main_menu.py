from aiogram import Bot
from aiogram.types import BotCommand

from aiogram.types import BotCommandScopeDefault, BotCommandScopeChat, BotCommandScopeAllPrivateChats


from lexicon.lexicon import LEXICON_COMMANDS


async def set_main_menu(bot: Bot):
    commands = [
        BotCommand(command=cmd, description=desc)
        for cmd, desc in LEXICON_COMMANDS.items()
    ]
    await bot.set_my_commands(commands, scope=BotCommandScopeDefault())