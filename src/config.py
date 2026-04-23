"""Application configuration loaded from environment variables."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    bot_token: str = field(default_factory=lambda: os.environ.get("BOT_TOKEN", ""))
    webapp_url: str = field(
        default_factory=lambda: os.environ.get("WEBAPP_URL", "http://localhost:8000/miniapp")
    )
    database_path: str = field(
        default_factory=lambda: os.environ.get("DATABASE_PATH", "data/rpg.db")
    )
    bot_secret: str = field(default_factory=lambda: os.environ.get("BOT_SECRET", ""))

    @property
    def database_dir(self) -> Path:
        return Path(self.database_path).parent


settings = Settings()
