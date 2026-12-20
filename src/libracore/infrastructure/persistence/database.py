from typing import Any

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.engine.interfaces import DBAPIConnection
from sqlalchemy.orm import sessionmaker

from libracore.infrastructure.persistence.models import Base


class Database:
    """Manage the database engine and session factory."""

    def __init__(self, database_url: str) -> None:
        engine_options = {}

        if database_url.startswith("sqlite"):
            engine_options["connect_args"] = {"check_same_thread": False}

        self.engine: Engine = create_engine(
            database_url,
            **engine_options,
        )

        if database_url.startswith("sqlite"):
            self._enable_sqlite_foreign_keys()

        self.session_factory = sessionmaker(
            bind=self.engine,
            expire_on_commit=False,
        )

    def _enable_sqlite_foreign_keys(self) -> None:
        """Enable foreign key enforcement for every SQLite connection."""

        @event.listens_for(self.engine, "connect")
        def enable_foreign_keys(
            dbapi_connection: DBAPIConnection,
            connection_record: Any,
        ) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    def dispose(self) -> None:
        """Dispose of the database engine."""
        self.engine.dispose()

    def create_tables(self) -> None:
        """Create all database tables."""
        Base.metadata.create_all(self.engine)
