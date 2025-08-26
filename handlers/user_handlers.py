from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest

from filters.subscribe import IsSubscribedFilter
from lexicon.lexicon import LEXICON_HANDLERS
from keyboards.participation import create_inline_participation



router = Router()

@router.callback_query(F.data == 'participation', IsSubscribedFilter())
async def answeer_participation(callback: CallbackQuery):
    response = LEXICON_HANDLERS['participation_true']
    try:
        await callback.message.edit_caption(
                caption=response['text'],
            )
    except TelegramBadRequest:
        await callback.message.edit_text(
                text=response['text'],
            )

@router.callback_query(F.data == 'participation')
async def answeer_participation(callback: CallbackQuery):
    response = LEXICON_HANDLERS['participation_false']
    await callback.message.answer_photo(photo=response['photo'],
        caption=response['text'], reply_markup=await create_inline_participation())
    await callback.message.delete()