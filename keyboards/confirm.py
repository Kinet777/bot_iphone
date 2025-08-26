from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


async def create_confirm_keyboard() -> InlineKeyboardMarkup:
    kb_builder = InlineKeyboardBuilder()
    
    kb_builder.row(
        InlineKeyboardButton(
            text="✅ Подтвердить",
            callback_data="confirm_post"
        ),
        InlineKeyboardButton(
            text="❌ Отменить",
            callback_data="cancel_post"
        )
    )
    
    return kb_builder.as_markup()