from __future__ import annotations

import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from app.commands import set_main_commands
from app.config import Config
from app.database.pool import Database
from app.handlers.common import router as common_router
from app.handlers.expense import router as expense_router
from app.handlers.stats import router as stats_router


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


async def main() -> None:
    setup_logging()

    try:
        from dotenv import load_dotenv

        load_dotenv()
    except Exception:
        pass

    config = Config.from_env()
    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    dp.include_router(common_router)
    dp.include_router(expense_router)
    dp.include_router(stats_router)

    db = Database(config.database_url)
    await db.connect()

    if os.getenv("AUTO_INIT_DB", "0") == "1":
        await db.ensure_schema()

    await set_main_commands(bot)

    try:
        await dp.start_polling(bot, db=db)
    finally:
        await db.disconnect()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
