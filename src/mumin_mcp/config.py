"""Configuration management for Mumin MCP."""

import os
from pathlib import Path
from typing import Optional


from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent.parent / ".env"


class Settings:
    """Application settings loaded from environment variables."""

    def __init__(self) -> None:
        # Load from .env file
        load_dotenv(env_path)

        self.db_url: str = os.getenv("DB_URL", "")
        self.db_user: Optional[str] = os.getenv("DB_USER")
        self.db_password: Optional[str] = os.getenv("DB_PASSWORD")
        self.db_host: str = os.getenv("DB_HOST", "localhost")
        self.db_port: str = os.getenv("DB_PORT", "5432")
        self.db_name: str = os.getenv("DB_NAME", "analytics")
        self.debug: bool = os.getenv("DEBUG", "false").lower() == "true"

        # Multi-database support
        self.db_analytics_url: str = os.getenv("DB_ANALYTICS", os.getenv("DB_URL", ""))
        self.db_lovable_url: str = os.getenv("DB_LOVABLE", "")

    @property
    def db_connection_string(self) -> str:
        """Build a SQLAlchemy connection string from components."""
        if self.db_analytics_url or self.db_lovable_url:
            return self.db_analytics_url or self.db_lovable_url

        if self.db_url:
            return self.db_url

        if self.db_user and self.db_password:
            return (
                f"postgresql://{self.db_user}:{self.db_password}"
                f"@{self.db_host}:{self.db_port}/{self.db_name}"
            )

        # Fallback using just user:password@host:port/db
        return f"postgresql://localhost:{self.db_port}/{self.db_name}"


settings = Settings()
