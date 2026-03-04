import asyncio
import os
import logging

from aiogram import Bot, Dispatcher
from handlers import router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "fake_bot_token")
bot = Bot(token=bot_token)
dp = Dispatcher()
dp.include_router(router)

async def main():
    logger.info("Bot is starting...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
