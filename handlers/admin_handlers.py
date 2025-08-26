from aiogram import Router, types, F, Bot
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.types import Message, ReplyKeyboardRemove, BotCommand, CallbackQuery, InputMediaPhoto
from aiogram.types import BotCommandScopeChat
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import default_state, State, StatesGroup
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.exceptions import TelegramForbiddenError
from aiogram.exceptions import TelegramBadRequest

from redis.asyncio import Redis

from lexicon.lexicon import LEXICON_HEANDLERS_ADMIN
from filters.fsm_filters import IsValidTelegramGroupLink, IsValidTelegramTag
from database.queries import add_channel, delete_channel, add_admin_tag
from keyboards.cancel import create_cancel_keyboard
from keyboards.confirm import create_confirm_keyboard
from database.users import get_statistics, get_all_user_ids, mark_user_dead
from filters.admin_filter import AdminFilter

redis = Redis(host='localhost')

storage = RedisStorage(redis=redis)


router = Router()

from collections import defaultdict

last_bot_messages = defaultdict(list)


class FSMFillForm(StatesGroup):
    fill_name_channel = State()
    fill_url_channel = State()
    fill_url_delete = State()
    fill_teg_admin = State()
    fill_post = State()
    confirm_post = State()

REDIS_LAST_MESSAGES_KEY = "last_bot_messages"
MAX_SAVED_MESSAGES = 3

# Получить список последних сообщений чата
async def get_last_bot_messages(redis: Redis, chat_id: int) -> list[int]:
    key = f"{REDIS_LAST_MESSAGES_KEY}:{chat_id}"
    return [int(mid) for mid in await redis.lrange(key, 0, -1)]

# Добавить новое сообщение в список последних и обрезать по длине
async def add_last_bot_message(redis: Redis, chat_id: int, message_id: int):
    key = f"{REDIS_LAST_MESSAGES_KEY}:{chat_id}"
    await redis.rpush(key, message_id)
    await redis.ltrim(key, -MAX_SAVED_MESSAGES, -1)

# Удалить все последние сообщения
async def delete_last_bot_messages(bot: Bot, redis: Redis, chat_id: int):
    key = f"{REDIS_LAST_MESSAGES_KEY}:{chat_id}"
    message_ids = await redis.lrange(key, 0, -1)

    for msg_id in message_ids:
        try:
            await bot.delete_message(chat_id=chat_id, message_id=int(msg_id))
        except Exception as e:
            print(f"⚠️ Не удалось удалить сообщение бота (ID {msg_id}): {e}")

    await redis.delete(key)




@router.message(lambda message: message.text == "➕ Добавить канал", StateFilter(default_state), AdminFilter())
async def add_channels_command(message: Message, state: FSMContext):
    await state.clear()

    try:
        await message.delete()
    except Exception as e:
        print(f"⚠️ Не удалось удалить сообщение пользователя: {e}")

    await delete_last_bot_messages(message.bot, redis, message.chat.id)

    sent = await message.answer(
        LEXICON_HEANDLERS_ADMIN['add_channel_name'],
        reply_markup=await create_cancel_keyboard()
    )

    await add_last_bot_message(redis, message.chat.id, sent.message_id)
    await state.set_state(FSMFillForm.fill_name_channel)


@router.message(StateFilter(FSMFillForm.fill_name_channel))
async def add_channels_name(message: Message, state: FSMContext):
    try:
        await message.delete()
    except Exception as e:
        print(f"Не удалось удалить сообщение пользователя: {e}")

    await state.update_data(channel_name=message.text)

    # Получаем последнее сообщение из Redis
    last_messages = await get_last_bot_messages(redis, message.chat.id)
    if not last_messages:
        return
    last_id = last_messages[-1]

    try:
        sent = await message.bot.edit_message_text(
            chat_id=message.chat.id,
            message_id=last_id,
            text=LEXICON_HEANDLERS_ADMIN['add_channel_url'],
            reply_markup=await create_cancel_keyboard()
        )
        await add_last_bot_message(redis, message.chat.id, sent.message_id)
    except TelegramBadRequest as e:
        print(f"Ошибка при редактировании сообщения: {e}")
        return

    await state.set_state(FSMFillForm.fill_url_channel)




@router.message(StateFilter(FSMFillForm.fill_url_channel), IsValidTelegramGroupLink())
async def add_channels_url_true(message: Message, state: FSMContext):
    try:
        await message.delete()
    except Exception as e:
        print(f"Не удалось удалить сообщение пользователя: {e}")

    data = await state.get_data()
    channel_name = data.get('channel_name')
    channel_link = message.text
    username = channel_link.removeprefix("https://t.me/").removeprefix("@")

    await add_channel(channel_username=username, channel_name=channel_name)

    last_messages = await get_last_bot_messages(redis, message.chat.id)
    if last_messages:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=last_messages[-1],
                text=LEXICON_HEANDLERS_ADMIN['add_channel_url_succsess']
            )
        except Exception as e:
            print(f"Ошибка при редактировании: {e}")

    await state.clear()




@router.message(StateFilter(FSMFillForm.fill_url_channel))
async def add_channels_url_false(message: Message, state: FSMContext):
    try:
        await message.delete()
    except Exception as e:
        print(f"Не удалось удалить сообщение пользователя: {e}")

    last_messages = await get_last_bot_messages(redis, message.chat.id)
    if last_messages:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=last_messages[-1],
                text=LEXICON_HEANDLERS_ADMIN['add_channel_url_error'],
                reply_markup=await create_cancel_keyboard()
            )
        except Exception as e:
            print(f"Ошибка при редактировании: {e}")




@router.message(lambda message: message.text == "➖ Удалить канал", StateFilter(default_state), AdminFilter())
async def remove_channels_command(message: Message, state: FSMContext):
    await state.clear()

    try:
        await message.delete()
    except Exception as e:
        print(f"⚠️ Не удалось удалить сообщение пользователя: {e}")

    await delete_last_bot_messages(message.bot, redis, message.chat.id)

    sent = await message.answer(
        LEXICON_HEANDLERS_ADMIN['remove_channel'],
        reply_markup=await create_cancel_keyboard()
    )
    await add_last_bot_message(redis, message.chat.id, sent.message_id)

    await state.set_state(FSMFillForm.fill_url_delete)



@router.message(StateFilter(FSMFillForm.fill_url_delete), IsValidTelegramGroupLink())
async def remove_channels_url_true(message: Message, state: FSMContext):
    try:
        await message.delete()
    except Exception as e:
        print(f"Не удалось удалить сообщение пользователя: {e}")

    channel_link = message.text
    username = channel_link.removeprefix("https://t.me/").removeprefix("@")
    await delete_channel(channel_username=username)

    last_messages = await get_last_bot_messages(redis, message.chat.id)
    if last_messages:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=last_messages[-1],
                text=LEXICON_HEANDLERS_ADMIN['remove_channel_succsess']
            )
        except Exception as e:
            print(f"Ошибка при редактировании: {e}")

    await state.clear()


@router.message(StateFilter(FSMFillForm.fill_url_delete))
async def remove_channels_url_false(message: Message, state: FSMContext):
    try:
        await message.delete()
    except Exception as e:
        print(f"Не удалось удалить сообщение пользователя: {e}")

    last_messages = await get_last_bot_messages(redis, message.chat.id)
    if last_messages:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=last_messages[-1],
                text=LEXICON_HEANDLERS_ADMIN['remove_channel_error'],
                reply_markup=await create_cancel_keyboard()
            )
        except Exception as e:
            print(f"Ошибка при редактировании: {e}")



@router.message(lambda message: message.text == "➕ Добавить админа", StateFilter(default_state), AdminFilter())
async def add_admin_command(message: Message, state: FSMContext):
    await state.clear()

    try:
        await message.delete()
    except Exception as e:
        print(f"⚠️ Не удалось удалить сообщение пользователя: {e}")

    await delete_last_bot_messages(message.bot, redis, message.chat.id)

    sent = await message.answer(
        LEXICON_HEANDLERS_ADMIN['add_admin'],
        reply_markup=await create_cancel_keyboard()
    )
    await add_last_bot_message(redis, message.chat.id, sent.message_id)

    await state.set_state(FSMFillForm.fill_teg_admin)



@router.message(StateFilter(FSMFillForm.fill_teg_admin), IsValidTelegramTag())
async def add_admin_teg_true(message: Message, state: FSMContext):
    try:
        await message.delete()
    except Exception as e:
        print(f"Не удалось удалить сообщение пользователя: {e}")

    admin_teg = message.text.removeprefix("@")
    await add_admin_tag(admin_tag=admin_teg)

    last_messages = await get_last_bot_messages(redis, message.chat.id)
    if last_messages:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=last_messages[-1],
                text=LEXICON_HEANDLERS_ADMIN['add_admin_success']
            )
        except Exception as e:
            print(f"Ошибка при редактировании: {e}")

    await state.clear()



@router.message(StateFilter(FSMFillForm.fill_teg_admin))
async def add_admin_teg_false(message: Message, state: FSMContext):
    try:
        await message.delete()
    except Exception as e:
        print(f"Не удалось удалить сообщение пользователя: {e}")

    last_messages = await get_last_bot_messages(redis, message.chat.id)
    if last_messages:
        try:
            await message.bot.edit_message_text(
                chat_id=message.chat.id,
                message_id=last_messages[-1],
                text=LEXICON_HEANDLERS_ADMIN['add_admin_error'],
                reply_markup=await create_cancel_keyboard()
            )
        except Exception as e:
            print(f"Ошибка при редактировании: {e}")




@router.message(lambda message: message.text == "📊 Статистика", StateFilter(default_state), AdminFilter())
async def show_stats(message: Message):
    chat_id = message.chat.id

    try:
        await message.delete()
    except Exception as e:
        print(f"⚠️ Не удалось удалить сообщение пользователя: {e}")

    await delete_last_bot_messages(message.bot, redis, chat_id)

    user_ids = await get_all_user_ids()
    for user_id in user_ids:
        try:
            await message.bot.send_chat_action(user_id, "typing")
        except TelegramForbiddenError:
            await mark_user_dead(user_id)
        except Exception as e:
            print(f"⚠️ Ошибка при проверке пользователя {user_id}: {e}")

    stats = await get_statistics()
    text = (
        f"📊 <b>Статистика:</b>\n"
        f"· Всего - {stats['total']}\n"
        f"· Живы - {stats['alive']}\n"
        f"· Мертвы - {stats['dead']}\n\n"
        f"👤 <b>Статистика по времени:</b>\n"
        f"· За сегодня - {stats['today']}\n"
        f"· За неделю - {stats['week']}\n"
        f"· За месяц - {stats['month']}"
    )

    sent = await message.answer(text, parse_mode="HTML")
    await add_last_bot_message(redis, chat_id, sent.message_id)





@router.message(lambda message: message.text == "📢 Рассылка", StateFilter(default_state), AdminFilter())
async def make_message_command(message: Message, state: FSMContext):
    await state.clear()

    try:
        await message.delete()
    except Exception as e:
        print(f"⚠️ Не удалось удалить сообщение пользователя: {e}")

    await delete_last_bot_messages(message.bot, redis, message.chat.id)

    sent = await message.answer(
        LEXICON_HEANDLERS_ADMIN['make_message'],
        reply_markup=await create_cancel_keyboard()
    )
    await add_last_bot_message(redis, message.chat.id, sent.message_id)

    await state.set_state(FSMFillForm.fill_post)





@router.message(StateFilter(FSMFillForm.fill_post))
async def handle_post(message: Message, state: FSMContext):
    try:
        await message.delete()
    except Exception as e:
        print(f"Не удалось удалить сообщение пользователя: {e}")

    data = {
        "text": message.text or "",
        "photo": message.photo[-1].file_id if message.photo else None,
        "caption": message.caption or ""
    }
    await state.update_data(post=data)

    last_messages = await get_last_bot_messages(redis, message.chat.id)
    last_bot_message_id = last_messages[-1] if last_messages else None

    if data["photo"]:
        media = InputMediaPhoto(media=data["photo"], caption=data["caption"])
        if last_bot_message_id:
            try:
                await message.bot.edit_message_media(
                    chat_id=message.chat.id,
                    message_id=last_bot_message_id,
                    media=media,
                    reply_markup=await create_confirm_keyboard()
                )
            except Exception as e:
                print(f"Ошибка при редактировании сообщения: {e}")
                sent = await message.answer_photo(
                    photo=data["photo"],
                    caption=data["caption"],
                    reply_markup=await create_confirm_keyboard()
                )
                last_bot_message_id = sent.message_id
        else:
            sent = await message.answer_photo(
                photo=data["photo"],
                caption=data["caption"],
                reply_markup=await create_confirm_keyboard()
            )
            last_bot_message_id = sent.message_id
    else:
        if last_bot_message_id:
            try:
                await message.bot.edit_message_text(
                    chat_id=message.chat.id,
                    message_id=last_bot_message_id,
                    text=data["text"],
                    reply_markup=await create_confirm_keyboard()
                )
            except Exception as e:
                print(f"Ошибка при редактировании текста: {e}")
                sent = await message.answer(
                    text=data["text"],
                    reply_markup=await create_confirm_keyboard()
                )
                last_bot_message_id = sent.message_id
        else:
            sent = await message.answer(
                text=data["text"],
                reply_markup=await create_confirm_keyboard()
            )
            last_bot_message_id = sent.message_id

    await add_last_bot_message(redis, message.chat.id, last_bot_message_id)
    await state.set_state(FSMFillForm.confirm_post)
    await state.update_data(post=data)



@router.callback_query(StateFilter(FSMFillForm.confirm_post))
async def confirm_callback(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    post = data.get("post", {})
    user_ids = await get_all_user_ids()
    success, failed = 0, 0

    # Удаляем сообщение с кнопками подтверждения
    try:
        await callback.message.delete()
    except Exception as e:
        print(f"⚠️ Не удалось удалить сообщение с кнопками: {e}")

    # Очищаем предыдущие сообщения бота
    await delete_last_bot_messages(callback.bot, redis, callback.message.chat.id)

    if callback.data == "confirm_post":
        # Отправляем сообщение о начале рассылки и сохраняем его ID
        processing_msg = await callback.message.answer("⏳ Начинаем рассылку...")
        await add_last_bot_message(redis, callback.message.chat.id, processing_msg.message_id)

        for user_id in user_ids:
            try:
                if post["photo"]:
                    await callback.bot.send_photo(chat_id=user_id, photo=post["photo"], caption=post["caption"])
                else:
                    await callback.bot.send_message(chat_id=user_id, text=post["text"])
                success += 1
            except Exception:
                await mark_user_dead(user_id)
                failed += 1

        # Удаляем сообщение о процессе рассылки
        try:
            await callback.bot.delete_message(
                chat_id=callback.message.chat.id,
                message_id=processing_msg.message_id
            )
        except Exception as e:
            print(f"⚠️ Не удалось удалить сообщение о процессе: {e}")

        # Отправляем финальный отчет и сохраняем его ID
        result_msg = await callback.message.answer(
            f"📤 Рассылка завершена\n✅ Успешно: {success}\n❌ Не удалось: {failed}"
        )
        await add_last_bot_message(redis, callback.message.chat.id, result_msg.message_id)

    else:  # cancel_post
        # Отправляем сообщение об отмене и сохраняем его ID
        cancel_msg = await callback.message.answer("❌ Рассылка отменена.")
        await add_last_bot_message(redis, callback.message.chat.id, cancel_msg.message_id)

    await state.clear()




@router.callback_query(F.data == 'cancel')
async def answer_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()

    try:
        await delete_last_bot_messages(callback.bot, redis, callback.message.chat.id)
        await callback.message.delete()
    except Exception as e:
        e

    sent = await callback.message.answer(LEXICON_HEANDLERS_ADMIN['cancel'])
    await add_last_bot_message(redis, callback.message.chat.id, sent.message_id)



