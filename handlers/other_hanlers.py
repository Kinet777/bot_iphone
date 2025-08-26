from aiogram import Router
from aiogram.types import Message

from lexicon.lexicon import LEXICON_HANDLERS

router = Router()


@router.message()
async def send_message(message: Message):
    response = LEXICON_HANDLERS['other']
    await message.answer(text=response['text'])