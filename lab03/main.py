import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import Command

from handlers.start import start_handler
from handlers.recommend import recommend_handler
from handlers.help import help_handler

from config import Config
from cf.recommend import all_top5_predictions


async def main() -> None:
    bot = Bot(token=Config.bot_token)
    dp = Dispatcher()

    dp.message.register(start_handler, Command("start"))
    dp.message.register(help_handler, Command("help"))
    dp.message.register(recommend_handler, Command("recommend"))

    await dp.start_polling(bot)


if __name__ == "__main__":
    print("starting bot...")
    asyncio.run(main())
    # all_recs = all_top5_predictions()
    # for user_id, recs in all_recs.items():
    #     print(f"User {user_id}: {recs}")