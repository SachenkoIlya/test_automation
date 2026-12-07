from aiogram.client.default  import DefaultBotProperties
from aiogram import Router, Bot, Dispatcher
import os
from aiogram.enums import ParseMode
from dotenv import load_dotenv
import asyncio
from bot.unload_or_update_reports import UnloadOrUpdateReports
from database.db import init_db
from bot.send_message import SendMessage
from bot.start import Start

load_dotenv()

async def create_bot():
    bot = Bot(
        token=os.getenv('TOKEN'),
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    
    dp = Dispatcher()
    return bot, dp


async def main():
    router = Router(name='main_router')
    
    router.include_router(Start().router)
    router.include_router(SendMessage().router)
    router.include_router(UnloadOrUpdateReports().router)

    await asyncio.to_thread(init_db)
    try:
        bot, dp = await create_bot()
    except Exception as e:
        print(f"error bot: {str(e)}")
        return 
    
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())