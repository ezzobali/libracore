from datetime import date
from uuid import uuid4

from sqlalchemy import Boolean, Date, String, create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Session

from libracore.infrastructure.persistence.database import Database
from libracore.infrastructure.persistence.models import (
    Base,
    BookModel,
    LoanModel,
    ReaderModel,
)


def test_base_is_sqlalchemy_declarative_base() -> None:
    assert issubclass(Base, DeclarativeBase)


def test_book_model_has_expected_columns() -> None:
    columns = BookModel.__table__.columns

    assert set(columns.keys()) == {
        "id",
        "title",
        "author",
        "isbn",
        "is_archived",
    }


def test_book_model_column_constraints() -> None:
    columns = BookModel.__table__.columns

    assert columns["id"].primary_key
    assert not columns["title"].nullable
    assert not columns["author"].nullable
    assert columns["isbn"].nullable
    assert not columns["is_archived"].nullable


def test_book_model_uses_expected_column_types() -> None:
    columns = BookModel.__table__.columns

    assert isinstance(columns["title"].type, String)
    assert isinstance(columns["author"].type, String)
    assert isinstance(columns["is_archived"].type, Boolean)


def test_book_model_uses_uuid_primary_key() -> None:
    assert BookModel.__table__.columns["id"].type.python_type is type(uuid4())


def test_book_model_can_be_persisted_in_sqlite() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    book = BookModel(
        title="Clean Architecture",
        author="Robert C. Martin",
    )

    with Session(engine) as session:
        session.add(book)
        session.commit()

        assert book.id is not None
        assert book.is_archived is False

    engine.dispose()


def test_book_model_can_be_retrieved_from_sqlite() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        book = BookModel(
            title="Domain-Driven Design",
            author="Eric Evans",
        )
        session.add(book)
        session.commit()
        book_id = book.id

    with Session(engine) as session:
        retrieved_book = session.scalar(
            select(BookModel).where(BookModel.id == book_id)
        )

        assert retrieved_book is not None
        assert retrieved_book.title == "Domain-Driven Design"
        assert retrieved_book.author == "Eric Evans"

    engine.dispose()


def test_reader_model_has_expected_columns() -> None:
    columns = ReaderModel.__table__.columns

    assert set(columns.keys()) == {
        "id",
        "first_name",
        "last_name",
        "email",
        "is_archived",
    }

    assert columns["id"].primary_key
    assert not columns["first_name"].nullable
    assert not columns["last_name"].nullable
    assert not columns["email"].nullable
    assert not columns["is_archived"].nullable


def test_reader_email_is_unique() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        reader_1 = ReaderModel(
            first_name="Alice",
            last_name="Smith",
            email="alice@example.com",
        )
        reader_2 = ReaderModel(
            first_name="Bob",
            last_name="Jones",
            email="alice@example.com",
        )

        session.add(reader_1)
        session.commit()

        session.add(reader_2)

        try:
            session.commit()
            raise AssertionError("Duplicate email should not be accepted.")
        except IntegrityError:
            session.rollback()

    engine.dispose()


def test_loan_model_has_expected_columns() -> None:
    columns = LoanModel.__table__.columns

    assert set(columns.keys()) == {
        "id",
        "book_id",
        "reader_id",
        "start_date",
        "due_date",
        "returned_at",
    }

    assert columns["id"].primary_key
    assert not columns["book_id"].nullable
    assert not columns["reader_id"].nullable
    assert not columns["start_date"].nullable
    assert not columns["due_date"].nullable
    assert columns["returned_at"].nullable


def test_loan_model_has_book_and_reader_foreign_keys() -> None:
    columns = LoanModel.__table__.columns

    assert any(
        isinstance(foreign_key.column.table, type(BookModel.__table__))
        and foreign_key.column.table.name == "books"
        for foreign_key in columns["book_id"].foreign_keys
    )

    assert any(
        foreign_key.column.table.name == "readers"
        for foreign_key in columns["reader_id"].foreign_keys
    )


def test_loan_model_uses_date_columns() -> None:
    columns = LoanModel.__table__.columns

    assert isinstance(columns["start_date"].type, Date)
    assert isinstance(columns["due_date"].type, Date)
    assert isinstance(columns["returned_at"].type, Date)


def test_loan_model_has_unique_index_for_active_loans() -> None:
    indexes = LoanModel.__table__.indexes

    active_loan_index = next(
        index for index in indexes if index.name == "uq_loans_active_book"
    )

    assert active_loan_index.unique is True
    assert active_loan_index.dialect_options["sqlite"]["where"] is not None


def test_database_rejects_two_active_loans_for_same_book() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        book = BookModel(
            title="Clean Architecture",
            author="Robert C. Martin",
        )
        reader_1 = ReaderModel(
            first_name="Alice",
            last_name="Smith",
            email="alice@example.com",
        )
        reader_2 = ReaderModel(
            first_name="Bob",
            last_name="Jones",
            email="bob@example.com",
        )

        session.add_all([book, reader_1, reader_2])
        session.commit()

        loan_1 = LoanModel(
            book_id=book.id,
            reader_id=reader_1.id,
            start_date=date(2026, 1, 1),
            due_date=date(2026, 1, 31),
        )
        loan_2 = LoanModel(
            book_id=book.id,
            reader_id=reader_2.id,
            start_date=date(2026, 2, 1),
            due_date=date(2026, 3, 3),
        )

        session.add(loan_1)
        session.commit()

        session.add(loan_2)

        try:
            session.commit()
            raise AssertionError("A book cannot have two active loans.")
        except IntegrityError:
            session.rollback()

    engine.dispose()


def test_database_allows_new_loan_after_previous_loan_is_returned() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        book = BookModel(
            title="Clean Architecture",
            author="Robert C. Martin",
        )
        reader_1 = ReaderModel(
            first_name="Alice",
            last_name="Smith",
            email="alice@example.com",
        )
        reader_2 = ReaderModel(
            first_name="Bob",
            last_name="Jones",
            email="bob@example.com",
        )

        session.add_all([book, reader_1, reader_2])
        session.commit()

        previous_loan = LoanModel(
            book_id=book.id,
            reader_id=reader_1.id,
            start_date=date(2026, 1, 1),
            due_date=date(2026, 1, 31),
        )
        session.add(previous_loan)
        session.commit()

        previous_loan.returned_at = date(2026, 1, 20)
        session.commit()

        new_loan = LoanModel(
            book_id=book.id,
            reader_id=reader_2.id,
            start_date=date(2026, 2, 1),
            due_date=date(2026, 3, 3),
        )
        session.add(new_loan)
        session.commit()

        assert new_loan.id is not None
        assert new_loan.returned_at is None

    engine.dispose()


def test_database_rejects_loan_with_unknown_book() -> None:
    database = Database("sqlite:///:memory:")
    engine = database.engine
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        reader = ReaderModel(
            first_name="Alice",
            last_name="Smith",
            email="alice@example.com",
        )
        session.add(reader)
        session.commit()

        loan = LoanModel(
            book_id=uuid4(),
            reader_id=reader.id,
            start_date=date(2026, 1, 1),
            due_date=date(2026, 1, 31),
        )
        session.add(loan)

        try:
            session.commit()
            raise AssertionError("Unknown book should be rejected.")
        except IntegrityError:
            session.rollback()

    engine.dispose()
