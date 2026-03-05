import asyncio

from aiogram import Bot, Dispatcher
from core.config import settings
from telegrambot.handlers import router

bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
dp = Dispatcher()
dp.include_router(router)

if __name__  == '__main__':
    asyncio.run(dp.start_polling(bot))