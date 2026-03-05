from aiogram import types

async def start_handler(message: types.Message) -> None:
    """
    Обработчик команды /start
    """
    text = (
        "Привет!\n\n"
        "Я демонстрационный чат-бот с коллаборативной фильтрацией.\n"
        "Рекомендую фильмы на основе оценок других пользователей "
        "из датасета MovieLens.\n\n"
        "Доступные команды:\n"
        "/recommend — получить рекомендации\n"
        "/help — справка"
    )
    await message.answer(text)