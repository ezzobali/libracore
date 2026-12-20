from sqlalchemy import Engine, inspect, text
from sqlalchemy.orm import Session

from libracore.infrastructure.persistence.database import Database
from libracore.infrastructure.persistence.models import Base


def test_database_creates_engine() -> None:
    database = Database("sqlite:///:memory:")

    assert isinstance(database.engine, Engine)

    database.dispose()


def test_database_creates_session_factory() -> None:
    database = Database("sqlite:///:memory:")

    with database.session_factory() as session:
        assert isinstance(session, Session)

    database.dispose()


def test_database_uses_provided_database_url() -> None:
    database = Database("sqlite:///:memory:")

    assert database.engine.url.database == ":memory:"

    database.dispose()


def test_database_creates_all_tables() -> None:
    database = Database("sqlite:///:memory:")

    try:
        database.create_tables()

        inspector = inspect(database.engine)
        actual_tables = set(inspector.get_table_names())
        expected_tables = set(Base.metadata.tables.keys())

        assert actual_tables == expected_tables
    finally:
        database.dispose()


def test_database_enables_sqlite_foreign_keys() -> None:
    database = Database("sqlite:///:memory:")

    try:
        with database.engine.connect() as connection:
            result = connection.execute(text("PRAGMA foreign_keys")).scalar_one()

        assert result == 1
    finally:
        database.dispose()
