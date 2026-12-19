from unittest.mock import Mock

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from libracore.infrastructure.persistence.book_repository import (
    BookRepositorySqlAlchemy,
)
from libracore.infrastructure.persistence.database import Database
from libracore.infrastructure.persistence.loan_repository import (
    LoanRepositorySqlAlchemy,
)
from libracore.infrastructure.persistence.models import Base, BookModel
from libracore.infrastructure.persistence.reader_repository import (
    ReaderRepositorySqlAlchemy,
)
from libracore.infrastructure.persistence.unit_of_work import (
    SqlAlchemyUnitOfWork,
)


def test_unit_of_work_creates_repositories_with_shared_session() -> None:
    database = Database("sqlite+pysqlite:///:memory:")
    unit_of_work = SqlAlchemyUnitOfWork(database.session_factory)

    try:
        with unit_of_work as uow:
            assert isinstance(uow.books, BookRepositorySqlAlchemy)
            assert isinstance(uow.readers, ReaderRepositorySqlAlchemy)
            assert isinstance(uow.loans, LoanRepositorySqlAlchemy)

            assert uow.books.session is uow.readers.session
            assert uow.readers.session is uow.loans.session
    finally:
        database.dispose()


def test_unit_of_work_can_be_imported() -> None:
    assert SqlAlchemyUnitOfWork is not None


def test_repositories_share_the_same_session() -> None:
    engine = create_engine("sqlite:///:memory:")
    session_factory = sessionmaker(bind=engine)

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        assert uow.books.session is uow.readers.session
        assert uow.readers.session is uow.loans.session

    engine.dispose()


def test_commit_persists_changes() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        book = BookModel(
            title="Clean Architecture",
            author="Robert C. Martin",
        )
        uow.session.add(book)
        uow.commit()

    with session_factory() as session:
        saved_book = (
            session.query(BookModel).filter_by(title="Clean Architecture").one_or_none()
        )

    assert saved_book is not None
    assert saved_book.author == "Robert C. Martin"

    engine.dispose()


def test_rollback_discards_changes() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        book = BookModel(
            title="Clean Architecture",
            author="Robert C. Martin",
        )
        uow.session.add(book)
        uow.rollback()

    with session_factory() as session:
        saved_book = (
            session.query(BookModel).filter_by(title="Clean Architecture").one_or_none()
        )

    assert saved_book is None

    engine.dispose()


def test_exception_triggers_automatic_rollback() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)

    with (
        pytest.raises(RuntimeError, match="Unexpected error"),
        SqlAlchemyUnitOfWork(session_factory) as uow,
    ):
        book = BookModel(
            title="Clean Architecture",
            author="Robert C. Martin",
        )
        uow.session.add(book)
        raise RuntimeError("Unexpected error")

    with session_factory() as session:
        saved_book = (
            session.query(BookModel).filter_by(title="Clean Architecture").one_or_none()
        )

    assert saved_book is None

    engine.dispose()


def test_session_is_closed_after_context_exit() -> None:
    engine = create_engine("sqlite:///:memory:")
    session_factory = sessionmaker(bind=engine)
    uow = SqlAlchemyUnitOfWork(session_factory)

    try:
        with uow:
            session = uow.session
            session.close = Mock(wraps=session.close)

        session.close.assert_called_once()
    finally:
        engine.dispose()


def test_commit_failure_rolls_back_and_closes_session() -> None:
    engine = create_engine("sqlite:///:memory:")
    session_factory = sessionmaker(bind=engine)
    uow = SqlAlchemyUnitOfWork(session_factory)

    try:
        with pytest.raises(RuntimeError, match="Commit failed"), uow:
            session = uow.session
            session.commit = Mock(side_effect=RuntimeError("Commit failed"))
            session.rollback = Mock(wraps=session.rollback)
            session.close = Mock(wraps=session.close)

            uow.commit()

        session.rollback.assert_called_once()
        session.close.assert_called_once()
    finally:
        engine.dispose()
