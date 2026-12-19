import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Settings:
    """Application configuration."""

    database_url: str = "sqlite:///libracore.db"

    @classmethod
    def from_environment(cls) -> "Settings":
        """Load application settings from environment variables."""
        return cls(
            database_url=os.getenv(
                "LIBRACORE_DATABASE_URL",
                "sqlite:///libracore.db",
            )
        )
