from __future__ import annotations

from decimal import Decimal
from typing import Any

import asyncpg


class Database:
    def __init__(self, dsn: str) -> None:
        self._dsn = dsn
        self._pool: asyncpg.Pool | None = None

    async def connect(self) -> None:
        self._pool = await asyncpg.create_pool(self._dsn, min_size=1, max_size=5)

    async def disconnect(self) -> None:
        if self._pool is not None:
            await self._pool.close()

    @property
    def pool(self) -> asyncpg.Pool:
        if self._pool is None:
            raise RuntimeError("Database pool is not initialized")
        return self._pool

    async def register_user(self, telegram_id: int, username: str | None, full_name: str) -> None:
        query = """
        INSERT INTO users (telegram_id, username, full_name)
        VALUES ($1, $2, $3)
        ON CONFLICT (telegram_id)
        DO UPDATE SET
            username = EXCLUDED.username,
            full_name = EXCLUDED.full_name,
            updated_at = NOW();
        """
        await self.pool.execute(query, telegram_id, username, full_name)

    async def add_expense(
        self,
        telegram_id: int,
        category: str,
        amount: Decimal,
        comment: str | None,
    ) -> None:
        query = """
        INSERT INTO expenses (telegram_id, category, amount, comment)
        VALUES ($1, $2, $3, $4);
        """
        await self.pool.execute(query, telegram_id, category, amount, comment)

    async def get_month_summary(self, telegram_id: int) -> list[asyncpg.Record]:
        query = """
        SELECT
            category,
            COUNT(*) AS items_count,
            SUM(amount) AS total_amount
        FROM expenses
        WHERE telegram_id = $1
          AND date_trunc('month', created_at) = date_trunc('month', NOW())
        GROUP BY category
        ORDER BY total_amount DESC, category ASC;
        """
        return await self.pool.fetch(query, telegram_id)

    async def get_month_total(self, telegram_id: int) -> Decimal:
        query = """
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        WHERE telegram_id = $1
          AND date_trunc('month', created_at) = date_trunc('month', NOW());
        """
        value = await self.pool.fetchval(query, telegram_id)
        return Decimal(str(value or 0))

    async def get_recent_expenses(self, telegram_id: int, limit: int = 5) -> list[asyncpg.Record]:
        query = """
        SELECT category, amount, comment, created_at
        FROM expenses
        WHERE telegram_id = $1
        ORDER BY created_at DESC
        LIMIT $2;
        """
        return await self.pool.fetch(query, telegram_id, limit)

    async def get_today_total(self, telegram_id: int) -> Decimal:
        query = """
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        WHERE telegram_id = $1
          AND created_at::date = CURRENT_DATE;
        """
        value = await self.pool.fetchval(query, telegram_id)
        return Decimal(str(value or 0))

    async def ensure_schema(self) -> None:
        """Optional helper for quick local start.

        In production it is better to apply sql/schema.sql manually or via migrations.
        """
        schema_sql = """
        CREATE TABLE IF NOT EXISTS users (
            telegram_id BIGINT PRIMARY KEY,
            username TEXT,
            full_name TEXT NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );

        CREATE TABLE IF NOT EXISTS expenses (
            id BIGSERIAL PRIMARY KEY,
            telegram_id BIGINT NOT NULL REFERENCES users(telegram_id) ON DELETE CASCADE,
            category VARCHAR(100) NOT NULL,
            amount NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
            comment TEXT,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );

        CREATE INDEX IF NOT EXISTS idx_expenses_telegram_id_created_at
            ON expenses (telegram_id, created_at DESC);
        """
        async with self.pool.acquire() as connection:
            await connection.execute(schema_sql)
