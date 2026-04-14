from aiogram.fsm.state import State, StatesGroup


class ExpenseForm(StatesGroup):
    category = State()
    amount = State()
    comment = State()
