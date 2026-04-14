# Expense Tracker Bot

Telegram bot for personal expense tracking.

## What this project does
This bot lets a user:
- register automatically on first start
- add expenses by category
- store data in PostgreSQL
- view monthly statistics
- view recent expenses
- cancel current input with FSM

## Stack
- Python
- aiogram 3
- PostgreSQL
- asyncpg
- python-dotenv

## Project structure
```text
expense-tracker-bot/
  app/
    handlers/
      common.py
      expense.py
      stats.py
    states/
      expense.py
    database/
      pool.py
    bot.py
    commands.py
    config.py
  sql/
    schema.sql
  .env.example
  .gitignore
  requirements.txt
  README.md
```

## Commands
- `/start` - register user and show help
- `/help` - show help
- `/add_expense` - add a new expense
- `/statistic` - show current month statistics
- `/recent` - show last 5 expenses
- `/cancel` - cancel current action
- `/skip` - skip optional comment step

## Quick start
### 1. Clone the repository
```bash
git clone https://github.com/your-username/expense-tracker-bot.git
cd expense-tracker-bot
```

### 2. Create virtual environment
```bash
python -m venv venv
```

Windows:
```bash
venv\Scripts\activate
```

Linux/macOS:
```bash
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Copy `.env.example` to `.env` and fill your values:
```env
BOT_TOKEN=your_telegram_bot_token
DATABASE_URL=postgresql://postgres:password@localhost:5432/expense_tracker
AUTO_INIT_DB=1
```

### 5. Prepare database
Option A: let the app create tables automatically with `AUTO_INIT_DB=1`.

Option B: apply SQL manually:
```bash
psql -U postgres -d expense_tracker -f sql/schema.sql
```

### 6. Run the bot
```bash
python -m app.bot
```

## Example flow
1. User sends `/start`
2. Bot registers the user in the database
3. User sends `/add_expense`
4. Bot asks for category
5. Bot asks for amount
6. Bot asks for optional comment
7. Expense is saved into PostgreSQL
8. User can check `/statistic` and `/recent`

## Why this project is useful
This project demonstrates:
- asynchronous Python development
- Telegram bot handlers in aiogram 3
- FSM state management
- PostgreSQL integration through asyncpg
- backend project structure
- input validation and error handling

## Notes
- Do not commit `.env` to GitHub
- It is better to use SQL migrations for bigger projects
- This project is suitable for junior Python/backend portfolio
