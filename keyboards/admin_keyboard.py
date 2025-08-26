from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def create_admin_panel_reply_keyboard() -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton(text="📊 Статистика"), KeyboardButton(text="➕ Добавить админа")],
        [KeyboardButton(text="📢 Рассылка"), KeyboardButton(text="➕ Добавить канал")],
        [KeyboardButton(text="➖ Удалить канал")]
    ]

    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        one_time_keyboard=False,
    )