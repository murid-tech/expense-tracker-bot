from __future__ import annotations

from decimal import Decimal, InvalidOperation

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.database.pool import Database
from app.states.expense import ExpenseForm

router = Router(name=__name__)


@router.message(Command("add_expense"))
async def cmd_add_expense(message: Message, state: FSMContext, db: Database) -> None:
    user = message.from_user
    if user is None:
        await message.answer("Не удалось определить пользователя Telegram.")
        return

    full_name = " ".join(part for part in [user.first_name, user.last_name] if part).strip()
    await db.register_user(user.id, user.username, full_name or "Telegram user")

    await state.set_state(ExpenseForm.category)
    await message.answer(
        "Введите категорию расхода.\n"
        "Например: еда, транспорт, подписки, учеба, развлечения"
    )


@router.message(ExpenseForm.category, F.text)
async def process_category(message: Message, state: FSMContext) -> None:
    category = (message.text or "").strip()
    if len(category) < 2:
        await message.answer("Категория слишком короткая. Введите минимум 2 символа.")
        return

    await state.update_data(category=category)
    await state.set_state(ExpenseForm.amount)
    await message.answer("Теперь введите сумму расхода. Например: 250 или 199.99")


@router.message(ExpenseForm.amount, F.text)
async def process_amount(message: Message, state: FSMContext) -> None:
    raw_amount = (message.text or "").strip().replace(",", ".")

    try:
        amount = Decimal(raw_amount)
    except InvalidOperation:
        await message.answer("Сумма должна быть числом. Пример: 350 или 99.90")
        return

    if amount <= 0:
        await message.answer("Сумма должна быть больше нуля.")
        return

    amount = amount.quantize(Decimal("0.01"))
    await state.update_data(amount=str(amount))
    await state.set_state(ExpenseForm.comment)
    await message.answer(
        "Введите комментарий к расходу или отправьте /skip, чтобы пропустить этот шаг."
    )


@router.message(ExpenseForm.comment, Command("skip"))
async def skip_comment(message: Message, state: FSMContext, db: Database) -> None:
    await save_expense(message=message, state=state, db=db, comment=None)


@router.message(ExpenseForm.comment, F.text)
async def process_comment(message: Message, state: FSMContext, db: Database) -> None:
    comment = (message.text or "").strip()
    await save_expense(message=message, state=state, db=db, comment=comment or None)


async def save_expense(
    message: Message,
    state: FSMContext,
    db: Database,
    comment: str | None,
) -> None:
    user = message.from_user
    if user is None:
        await message.answer("Не удалось определить пользователя Telegram.")
        await state.clear()
        return

    data = await state.get_data()
    category = str(data["category"])
    amount = Decimal(str(data["amount"]))

    await db.add_expense(
        telegram_id=user.id,
        category=category,
        amount=amount,
        comment=comment,
    )
    await state.clear()

    text = (
        "Расход сохранен.\n"
        f"Категория: {category}\n"
        f"Сумма: {amount:.2f}\n"
        f"Комментарий: {comment or '—'}"
    )
    await message.answer(text)
