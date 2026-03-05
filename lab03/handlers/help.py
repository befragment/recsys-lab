from aiogram import types

async def help_handler(message: types.Message) -> None:
    """
    Обработчик команды /help
    """
    text = (
        "Справка\n\n"
        "Реализованный метод:\n"
        "User-Based Collaborative Filtering\n\n"
        "Мера сходства:\n"
        "Коэффициент корреляции Пирсона\n\n"
        "Исходные данные:\n"
        "MovieLens (ml-latest-small)\n\n"
        "Принцип работы:\n"
        "1. Для целевого пользователя ищутся похожие пользователи\n"
        "2. Сходство вычисляется по коэффициенту Пирсона\n"
        "3. Оценки фильмов прогнозируются как взвешенное отклонение\n"
        "   от средней оценки пользователя\n\n"
        "Команды:\n"
        "/start — стартовое сообщение\n"
        "/recommend — рекомендации\n"
        "/help — справка"
    )
    await message.answer(text)