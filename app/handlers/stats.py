from __future__ import annotations

from decimal import Decimal

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.database.pool import Database

router = Router(name=__name__)


def format_money(value: Decimal) -> str:
    return f"{value:.2f}"


@router.message(Command("statistic"))
async def cmd_statistic(message: Message, db: Database) -> None:
    user = message.from_user
    if user is None:
        await message.answer("Не удалось определить пользователя Telegram.")
        return

    rows = await db.get_month_summary(user.id)
    month_total = await db.get_month_total(user.id)
    today_total = await db.get_today_total(user.id)

    if not rows:
        await message.answer(
            "За текущий месяц пока нет расходов.\n"
            "Добавь первый через /add_expense"
        )
        return

    lines = [
        "Статистика за текущий месяц:",
        f"Всего за сегодня: {format_money(today_total)}",
        f"Всего за месяц: {format_money(month_total)}",
        "",
        "По категориям:",
    ]

    for row in rows:
        lines.append(
            f"- {row['category']}: {format_money(Decimal(str(row['total_amount'])))} "
            f"({row['items_count']} запис.)"
        )

    await message.answer("\n".join(lines))


@router.message(Command("recent"))
async def cmd_recent(message: Message, db: Database) -> None:
    user = message.from_user
    if user is None:
        await message.answer("Не удалось определить пользователя Telegram.")
        return

    rows = await db.get_recent_expenses(user.id, limit=5)
    if not rows:
        await message.answer("Пока нет сохраненных расходов.")
        return

    lines = ["Последние 5 расходов:"]
    for row in rows:
        created_at = row["created_at"].strftime("%d.%m.%Y %H:%M")
        amount = Decimal(str(row["amount"]))
        comment = row["comment"] or "—"
        lines.append(
            f"- {created_at} | {row['category']} | {format_money(amount)} | {comment}"
        )

    await message.answer("\n".join(lines))
