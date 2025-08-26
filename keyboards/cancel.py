from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

async def create_cancel_keyboard() -> InlineKeyboardMarkup:
    kb_builder = InlineKeyboardBuilder()
    
    kb_builder.add(
        InlineKeyboardButton(
            text="❌ Отменить",
            callback_data="cancel"
        )
    )
    
    return kb_builder.as_markup()