from aiogram import Router, types
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.types import Message, ReplyKeyboardRemove, BotCommand
from aiogram.types import BotCommandScopeChat
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import default_state

from keyboards.participation import create_inline_participation
from lexicon.lexicon import LEXICON_HANDLERS
from database.queries import get_admin_tags
from database.users import add_or_update_user
from keyboards.admin_keyboard import create_admin_panel_reply_keyboard

router = Router()

admin_ids = []

@router.message(CommandStart(), StateFilter(default_state))
async def bot_start_programm(message: Message):
    username = message.from_user.username
    chat_id = message.from_user.id
    bot = message.bot

    await add_or_update_user(user_id=chat_id, username=username or "")
    admins = await get_admin_tags()

    if username and username.lower() in [admin.lower() for admin in admins]:
        print(f"Добавлен админ: {username} (id {chat_id})")

        # Отправляем стартовое сообщение с фото и обычной клавиатурой для админа
        response = LEXICON_HANDLERS[message.text]
        await message.answer_photo(
            photo=response['photo'],
            caption=response['text'],
            reply_markup=create_admin_panel_reply_keyboard()  # обычные кнопки снизу
        )

    else:
        # Обычному пользователю — просто фото + кнопка "участвовать"
        response = LEXICON_HANDLERS[message.text]
        await message.answer_photo(
            photo=response['photo'],
            caption=response['text'],
            reply_markup=await create_inline_participation()
        )

@router.message(Command(commands='help'), StateFilter(default_state))
async def process_help_command(message: Message):
    await message.answer(LEXICON_HANDLERS[message.text])

@router.message(Command(commands='participation'), StateFilter(default_state))
async def process_participation_command(message: Message):
    response = LEXICON_HANDLERS[message.text]
    await message.answer_photo(photo=response['photo'],
        caption=response['text'], reply_markup=await create_inline_participation())