from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from subscription.Channels import CHANNELS_TO_CHECK 
from database.queries import get_channels_dict


async def create_inline_participation() -> InlineKeyboardMarkup:
    kb_builder = InlineKeyboardBuilder()

    CHANNELS_TO_CHECK = await get_channels_dict()

    # Для каждого канала добавляем кнопку "Подписаться"
    for channel_name, channel_link in CHANNELS_TO_CHECK.items():
        channel_url = f"https://t.me/{channel_link}"

        kb_builder.add(
            InlineKeyboardButton(
                text=f"Подписаться на {channel_name}",
                url=channel_url
            )
        )

    # Кнопка "Участвовать" после подписки
    kb_builder.add(
        InlineKeyboardButton(
            text="Участвовать",
            callback_data="participation"
        )
    )

    kb_builder.adjust(1)  # Расставляем кнопки по одной в ряд

    return kb_builder.as_markup()
