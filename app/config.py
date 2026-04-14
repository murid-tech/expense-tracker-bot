from __future__ import annotations

from dataclasses import dataclass
import os


@dataclass(slots=True)
class Config:
    bot_token: str
    database_url: str

    @classmethod
    def from_env(cls) -> "Config":
        bot_token = os.getenv("BOT_TOKEN", "").strip()
        database_url = os.getenv("DATABASE_URL", "").strip()

        if not bot_token:
            raise ValueError("BOT_TOKEN is not set. Add it to your environment or .env file.")
        if not database_url:
            raise ValueError("DATABASE_URL is not set. Add it to your environment or .env file.")

        return cls(bot_token=bot_token, database_url=database_url)
