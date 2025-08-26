from typing import Dict, Union
from pathlib import Path
from aiogram.types import FSInputFile  # Изменено с InputFile на FSInputFile

# Получаем абсолютный путь к фото
photo_path = Path(__file__).parent.parent / "static" / "photo_2025-04-20_22-26-13.jpg"

# Проверяем существование файла
if not photo_path.exists():
    raise FileNotFoundError(f"Photo not found at {photo_path}")

# Тип для сложных ответов
HandlerResponse = Dict[str, Union[str, FSInputFile]]  # Изменено на FSInputFile

LEXICON_COMMANDS = {
    '/start': 'Перезапуск бота',
    '/help': 'Справка по работе бота',
    '/participation': 'Принять участие'
}





LEXICON_HEANDLERS_ADMIN: Dict[str, str] = {
    'add_channel_name': 'Чтобы добавить канал в список необходимых подписок, отправьте название канала (будет отображаться на кнопке)',
    'add_channel_url': 'Отлично! Теперь добавьте ссылку на канал (пример: https://t.me/testChannelForTgBot, канал должен быть публичным)',
    'add_channel_url_error': 'Пожалуйста убедитесь, что ссылка на канал соответствует примеру (пример: https://t.me/testChannelForTgBot)',
    'add_channel_url_succsess': 'Супер! Новый канал добавлен! \n'
                                '❗️ <b>Не забывайте добавлять бота как админа в канал, иначе подписки будут работать неправильно</b> \n\n'
                                '<i>Для проверки работоспособности используйте /participation</i>',
    'remove_channel': 'Для удаления канала пришлите ссылку на канал, который хотите удалить из списка (пример: https://t.me/testChannelForTgBot)',
    'remove_channel_succsess': 'Успешно удален канал!',
    'remove_channel_error': 'Пожалуйста убедитесь, что ссылка на канал соответствует примеру (пример: https://t.me/testChannelForTgBot)',
    'add_admin': 'Для добавления админа пришлите его тег в телеграмм (пример: @Kinetnet)',
    'add_admin_success': '✅ <b>Успешно добавлен админ</b>\n\n'
                        '<i>Для получения админского меню, необходимо перезапустить бота, если человек, которого добавили в админы, ранее пользовался этим ботом</i>',
    'add_admin_error': 'Проверьте правильность написания тега (пример: @Kinetnet)',
    'make_message': 'Напишите пост, при желании прикрепите фото (пост отправится всем пользователям сразу после отправки в бота!)',
    'cancel': 'Используйте кнопки команд'
}

LEXICON_HANDLERS: Dict[str, Union[str, HandlerResponse]] = {
    '/start': {
        'photo': FSInputFile(photo_path),  # Используем FSInputFile вместо InputFile
        'text': '🆘 <b>IPHONE 15 PRO MAX/ MACBOOK AIR M2 / AIRPODS PRO - ЗА ПОДПИСКУ!</b> 🆘\n\n'
            '🪡 <b><u>35 ПРИЗОВЫХ МЕСТ</u></b> 🪡\n\n'
            '<i><u>Условия максимально простые : просто подписаться на спонсоров!</u></i>\n\n'
            '⏳ <i>Итоги подводим 01.06.2025 среди подписчиков спонсорских каналов</i>\n\n'
            '❗️ <b>Так что подписка обязательна НА ВСЕ КАНАЛЫ!</b>\n\n'
            '✅ <b>Мы разыгрываем : 5 MacBook Pro / 10 iPhone 16 pro max / 20 AirPods Pro</b> ✅\n\n'
            '🔘 Участников: 1732\n'
            '🔘 Призовых мест: 35'
    },
    '/help': (
        'Этот бот позволяет вам принять участие в розыгрыше нового <b>IPHONE 15 PRO MAX/ MACBOOK AIR M2 / AIRPODS PRO - ЗА ПОДПИСКУ!</b>\n\n! '
        'Для участия нужно:\n'
        '1. Нажать кнопку участвовать под фото после запуска бота (нужно обязательно подписаться на каналы спонсоров)\n'
        'ИЛИ\n'
        '2. Использовать команду /participation из меню (нужно обязательно подписаться на каналы спонсоров)\n\n'
        'Результаты розыгрыша будут опубликованы здесь\n'
        '🍀 Желаем удачи! 🍀'
    ),
    '/participation': {
        'photo': FSInputFile(photo_path),  # Используем FSInputFile вместо InputFile
        'text': '🆘 <b>IPHONE 15 PRO MAX/ MACBOOK AIR M2 / AIRPODS PRO - ЗА ПОДПИСКУ!</b> 🆘\n\n'
            '🪡 <b><u>35 ПРИЗОВЫХ МЕСТ</u></b> 🪡\n\n'
            '<i><u>Условия максимально простые : просто подписаться на спонсоров!</u></i>\n\n'
            '⏳ <i>Итоги подводим 01.06.2025 среди подписчиков спонсорских каналов</i>\n\n'
            '❗️ <b>Так что подписка обязательна НА ВСЕ КАНАЛЫ!</b>\n\n'
            '✅ <b>Мы разыгрываем : 5 MacBook Pro / 10 iPhone 16 pro max / 20 AirPods Pro</b> ✅\n\n'
            '🔘 Участников: 1732\n'
            '🔘 Призовых мест: 35'
    },
    'participation_true': {
        'photo': FSInputFile(photo_path),
        'text': '✅ <b>Вы успешно зарегистрировались в розыгрыше</b> ✅\n\n'
        '<u>Результаты розыгрыша будут объясвлены в этом боте (не блокируйте бота) 01.06.2025</u>\n\n'
        '🍀 Желаем удачи! 🍀'
    },
    'participation_false': {
        'photo': FSInputFile(photo_path),
        'text': '❌ <b>Вы не подписаны на каналы спонсоров</b> ❌\n\n'
        '❗️ Для участия в розыгрыше необходима подписка на все каналы спонсоров'
    },
    'other': {
        'text': '<b>Для взаимодействия с ботом используйте команды в menu </b>'
    }

} 