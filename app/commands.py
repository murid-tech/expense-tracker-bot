from aiogram.types import BotCommand


async def set_main_commands(bot) -> None:
    commands = [
        BotCommand(command="start", description="Запуск бота"),
        BotCommand(command="help", description="Помощь по командам"),
        BotCommand(command="add_expense", description="Добавить расход"),
        BotCommand(command="statistic", description="Статистика за месяц"),
        BotCommand(command="recent", description="Последние расходы"),
        BotCommand(command="cancel", description="Отменить действие"),
        BotCommand(command="skip", description="Пропустить шаг во время ввода"),
    ]
    await bot.set_my_commands(commands)
