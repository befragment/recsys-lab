from aiogram import types

from cf.recommend import get_recommender
from data.movies import movies


TEST_USER_ID = 22
UBCF: str = "userbased"
SVD: str = "svd"
recommender = get_recommender(SVD)


async def recommend_handler(message: types.Message) -> None:
    print("recieved recommendations request")
    recommendations = recommender(TEST_USER_ID, normalized=True)

    if not recommendations:
        await message.answer("Не удалось сформировать рекомендации.")
        return

    text = "Рекомендуемые фильмы для вас:\n\n"

    for movie_id, predicted_rating in recommendations:
        title = movies.get(movie_id, "Неизвестный фильм")
        text += f"{title} — прогноз: {predicted_rating:.2f}\n"

    await message.answer(text)
