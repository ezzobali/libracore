from sqlalchemy import Engine
from sqlalchemy.orm import Session

from libracore.infrastructure.persistence.database import Database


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
