from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.database.pool import Database

router = Router(name=__name__)


HELP_TEXT = """
Доступные команды:
/start - регистрация и запуск бота
/help - показать помощь
/add_expense - добавить новый расход
/statistic - статистика за текущий месяц
/recent - последние 5 расходов
/cancel - отменить текущее действие
""".strip()


@router.message(Command("start"))
async def cmd_start(message: Message, db: Database) -> None:
    user = message.from_user
    if user is None:
        await message.answer("Не удалось определить пользователя Telegram.")
        return

    full_name = " ".join(part for part in [user.first_name, user.last_name] if part).strip()
    await db.register_user(user.id, user.username, full_name or "Telegram user")

    text = (
        "Привет! Я бот для учета расходов.\n\n"
        "Сначала я зарегистрировал тебя в базе, теперь можно пользоваться командами.\n\n"
        f"{HELP_TEXT}"
    )
    await message.answer(text)


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(HELP_TEXT)


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    current_state = await state.get_state()
    if current_state is None:
        await message.answer("Сейчас нет активного действия для отмены.")
        return

    await state.clear()
    await message.answer("Текущее действие отменено.")
