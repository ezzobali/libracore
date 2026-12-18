from datetime import date

import pytest

from libracore.domain.entities.book import Book
from libracore.domain.entities.loan import Loan
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email
from libracore.domain.value_objects.loan_period import LoanPeriod
from libracore.infrastructure.persistence.database import Database
from libracore.infrastructure.persistence.loan_repository import (
    LoanRepositorySqlAlchemy,
)
from libracore.infrastructure.persistence.models import (
    Base,
    BookModel,
    LoanModel,
    ReaderModel,
)


def test_add_persists_loan_in_database() -> None:

    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    book = Book(title="Clean Architecture", author="Robert C. Martin")
    reader = Reader(
        first_name="John",
        last_name="Doe",
        email=Email("john.doe@example.com"),
    )
    loan = Loan(
        book=book,
        reader=reader,
        period=LoanPeriod(
            start_date=date(2026, 12, 1),
            due_date=date(2026, 12, 31),
        ),
    )

    with database.session_factory() as session:
        session.add_all(
            [
                BookModel(
                    id=book.id,
                    title=book.title,
                    author=book.author,
                    isbn=None,
                    is_archived=book.is_archived,
                ),
                ReaderModel(
                    id=reader.id,
                    first_name=reader.first_name,
                    last_name=reader.last_name,
                    email=str(reader.email),
                    is_archived=reader.is_archived,
                ),
            ]
        )
        session.commit()

        repository = LoanRepositorySqlAlchemy(session)
        repository.add(loan)
        session.commit()

        saved_loan = session.get(LoanModel, loan.id)

        assert saved_loan is not None
        assert saved_loan.book_id == book.id
        assert saved_loan.reader_id == reader.id
        assert saved_loan.start_date == date(2026, 12, 1)
        assert saved_loan.due_date == date(2026, 12, 31)
        assert saved_loan.returned_at is None

    database.dispose()


def test_get_by_id_returns_loan_from_database() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        book = Book(title="Clean Code", author="Robert C. Martin")
        reader = Reader(
            first_name="John",
            last_name="Doe",
            email=Email("john@example.com"),
        )
        loan = Loan(
            book=book,
            reader=reader,
            period=LoanPeriod(
                start_date=date(2026, 12, 1),
                due_date=date(2026, 12, 31),
            ),
        )

        session.add_all(
            [
                BookModel(
                    id=book.id,
                    title=book.title,
                    author=book.author,
                    isbn=str(book.isbn) if book.isbn else None,
                    is_archived=book.is_archived,
                ),
                ReaderModel(
                    id=reader.id,
                    first_name=reader.first_name,
                    last_name=reader.last_name,
                    email=str(reader.email),
                    is_archived=reader.is_archived,
                ),
            ]
        )
        session.commit()

        repository = LoanRepositorySqlAlchemy(session)
        repository.add(loan)
        session.commit()

        retrieved_loan = repository.get_by_id(loan.id)

        assert retrieved_loan is not None
        assert retrieved_loan.id == loan.id
        assert retrieved_loan.book.id == book.id
        assert retrieved_loan.reader.id == reader.id
        assert retrieved_loan.period.start_date == loan.period.start_date
        assert retrieved_loan.period.due_date == loan.period.due_date

    database.dispose()


def test_get_all_returns_all_loans() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        book1 = Book(title="Clean Code", author="Robert C. Martin")
        book2 = Book(title="The Pragmatic Programmer", author="David Thomas")
        reader = Reader(
            first_name="John",
            last_name="Doe",
            email=Email("john@example.com"),
        )

        session.add_all(
            [
                BookModel(
                    id=book1.id,
                    title=book1.title,
                    author=book1.author,
                    isbn=None,
                    is_archived=False,
                ),
                BookModel(
                    id=book2.id,
                    title=book2.title,
                    author=book2.author,
                    isbn=None,
                    is_archived=False,
                ),
                ReaderModel(
                    id=reader.id,
                    first_name=reader.first_name,
                    last_name=reader.last_name,
                    email=str(reader.email),
                    is_archived=False,
                ),
            ]
        )
        session.commit()

        loan1 = Loan(
            book=book1,
            reader=reader,
            period=LoanPeriod(
                start_date=date(2026, 12, 1),
                due_date=date(2026, 12, 31),
            ),
        )
        loan2 = Loan(
            book=book2,
            reader=reader,
            period=LoanPeriod(
                start_date=date(2026, 12, 2),
                due_date=date(2027, 1, 1),
            ),
        )

        repository = LoanRepositorySqlAlchemy(session)
        repository.add(loan1)
        repository.add(loan2)
        session.commit()

        loans = repository.get_all()

        assert len(loans) == 2
        assert {loan.id for loan in loans} == {loan1.id, loan2.id}

    database.dispose()


def test_get_active_by_book_id_returns_active_loan() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        book = Book(title="Clean Code", author="Robert C. Martin")
        reader = Reader(
            first_name="John",
            last_name="Doe",
            email=Email("john@example.com"),
        )

        session.add_all(
            [
                BookModel(
                    id=book.id,
                    title=book.title,
                    author=book.author,
                    isbn=None,
                    is_archived=False,
                ),
                ReaderModel(
                    id=reader.id,
                    first_name=reader.first_name,
                    last_name=reader.last_name,
                    email=str(reader.email),
                    is_archived=False,
                ),
            ]
        )
        session.commit()

        loan = Loan(
            book=book,
            reader=reader,
            period=LoanPeriod(
                start_date=date(2026, 12, 1),
                due_date=date(2026, 12, 31),
            ),
        )

        repository = LoanRepositorySqlAlchemy(session)
        repository.add(loan)
        session.commit()

        active_loan = repository.get_active_by_book_id(book.id)

        assert active_loan is not None
        assert active_loan.id == loan.id
        assert active_loan.returned_at is None

    database.dispose()


def test_get_active_by_reader_id_returns_active_loans() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        book1 = Book(title="Clean Code", author="Robert C. Martin")
        book2 = Book(
            title="The Pragmatic Programmer",
            author="David Thomas",
        )
        reader = Reader(
            first_name="John",
            last_name="Doe",
            email=Email("john@example.com"),
        )

        session.add_all(
            [
                BookModel(
                    id=book1.id,
                    title=book1.title,
                    author=book1.author,
                    isbn=None,
                    is_archived=False,
                ),
                BookModel(
                    id=book2.id,
                    title=book2.title,
                    author=book2.author,
                    isbn=None,
                    is_archived=False,
                ),
                ReaderModel(
                    id=reader.id,
                    first_name=reader.first_name,
                    last_name=reader.last_name,
                    email=str(reader.email),
                    is_archived=False,
                ),
            ]
        )
        session.commit()

        loan1 = Loan(
            book=book1,
            reader=reader,
            period=LoanPeriod(
                start_date=date(2026, 12, 1),
                due_date=date(2026, 12, 31),
            ),
        )
        loan2 = Loan(
            book=book2,
            reader=reader,
            period=LoanPeriod(
                start_date=date(2026, 12, 2),
                due_date=date(2027, 1, 1),
            ),
        )

        repository = LoanRepositorySqlAlchemy(session)
        repository.add(loan1)
        repository.add(loan2)
        session.commit()

        active_loans = repository.get_active_by_reader_id(reader.id)

        assert len(active_loans) == 2
        assert {loan.id for loan in active_loans} == {
            loan1.id,
            loan2.id,
        }
        assert all(loan.returned_at is None for loan in active_loans)

    database.dispose()


def test_get_overdue_returns_only_active_overdue_loans() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    today = date(2026, 12, 18)

    with database.session_factory() as session:
        book1 = Book(title="Clean Code", author="Robert C. Martin")
        book2 = Book(title="The Pragmatic Programmer", author="David Thomas")
        book3 = Book(title="Domain-Driven Design", author="Eric Evans")

        reader = Reader(
            first_name="John",
            last_name="Doe",
            email=Email("john@example.com"),
        )

        session.add_all(
            [
                BookModel(
                    id=book.id,
                    title=book.title,
                    author=book.author,
                    isbn=None,
                    is_archived=False,
                )
                for book in (book1, book2, book3)
            ]
        )
        session.add(
            ReaderModel(
                id=reader.id,
                first_name=reader.first_name,
                last_name=reader.last_name,
                email=str(reader.email),
                is_archived=False,
            )
        )
        session.commit()

        overdue_loan = Loan(
            book=book1,
            reader=reader,
            period=LoanPeriod(
                start_date=date(2026, 11, 1),
                due_date=date(2026, 12, 10),
            ),
        )
        returned_loan = Loan(
            book=book2,
            reader=reader,
            period=LoanPeriod(
                start_date=date(2026, 11, 1),
                due_date=date(2026, 12, 10),
            ),
        )
        not_overdue_loan = Loan(
            book=book3,
            reader=reader,
            period=LoanPeriod(
                start_date=date(2026, 12, 1),
                due_date=date(2026, 12, 25),
            ),
        )

        returned_loan.return_book(date(2026, 12, 12))

        repository = LoanRepositorySqlAlchemy(session)
        repository.add(overdue_loan)
        repository.add(returned_loan)
        repository.add(not_overdue_loan)
        session.commit()

        overdue_loans = repository.get_overdue(today)

        assert len(overdue_loans) == 1
        assert overdue_loans[0].id == overdue_loan.id

    database.dispose()


def test_get_history_by_reader_id_returns_all_reader_loans() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        book1 = Book(title="Clean Code", author="Robert C. Martin")
        book2 = Book(
            title="The Pragmatic Programmer",
            author="David Thomas",
        )
        reader = Reader(
            first_name="John",
            last_name="Doe",
            email=Email("john@example.com"),
        )

        session.add_all(
            [
                BookModel(
                    id=book1.id,
                    title=book1.title,
                    author=book1.author,
                    isbn=None,
                    is_archived=False,
                ),
                BookModel(
                    id=book2.id,
                    title=book2.title,
                    author=book2.author,
                    isbn=None,
                    is_archived=False,
                ),
                ReaderModel(
                    id=reader.id,
                    first_name=reader.first_name,
                    last_name=reader.last_name,
                    email=str(reader.email),
                    is_archived=False,
                ),
            ]
        )
        session.commit()

        loan1 = Loan(
            book=book1,
            reader=reader,
            period=LoanPeriod(
                start_date=date(2026, 11, 1),
                due_date=date(2026, 11, 30),
            ),
        )
        loan2 = Loan(
            book=book2,
            reader=reader,
            period=LoanPeriod(
                start_date=date(2026, 12, 1),
                due_date=date(2026, 12, 31),
            ),
        )
        loan1.return_book(date(2026, 11, 20))

        repository = LoanRepositorySqlAlchemy(session)
        repository.add(loan1)
        repository.add(loan2)
        session.commit()

        history = repository.get_history_by_reader_id(reader.id)

        assert len(history) == 2
        assert {loan.id for loan in history} == {loan1.id, loan2.id}
        assert any(loan.returned_at is not None for loan in history)
        assert any(loan.returned_at is None for loan in history)

    database.dispose()


def test_get_history_by_book_id_returns_all_book_loans() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        book = Book(title="Clean Code", author="Robert C. Martin")

        reader1 = Reader(
            first_name="John",
            last_name="Doe",
            email=Email("john@example.com"),
        )
        reader2 = Reader(
            first_name="Jane",
            last_name="Doe",
            email=Email("jane@example.com"),
        )

        session.add(
            BookModel(
                id=book.id,
                title=book.title,
                author=book.author,
                isbn=None,
                is_archived=False,
            )
        )
        session.add_all(
            [
                ReaderModel(
                    id=reader1.id,
                    first_name=reader1.first_name,
                    last_name=reader1.last_name,
                    email=str(reader1.email),
                    is_archived=False,
                ),
                ReaderModel(
                    id=reader2.id,
                    first_name=reader2.first_name,
                    last_name=reader2.last_name,
                    email=str(reader2.email),
                    is_archived=False,
                ),
            ]
        )
        session.commit()

        loan1 = Loan(
            book=book,
            reader=reader1,
            period=LoanPeriod(
                start_date=date(2026, 11, 1),
                due_date=date(2026, 11, 30),
            ),
        )
        loan2 = Loan(
            book=book,
            reader=reader2,
            period=LoanPeriod(
                start_date=date(2026, 12, 1),
                due_date=date(2026, 12, 31),
            ),
        )
        loan1.return_book(date(2026, 11, 20))

        repository = LoanRepositorySqlAlchemy(session)
        repository.add(loan1)
        repository.add(loan2)
        session.commit()

        history = repository.get_history_by_book_id(book.id)

        assert len(history) == 2
        assert {loan.id for loan in history} == {loan1.id, loan2.id}
        assert {loan.reader.id for loan in history} == {
            reader1.id,
            reader2.id,
        }

    database.dispose()


def test_update_persists_loan_return_date() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        book = Book(title="Clean Code", author="Robert C. Martin")
        reader = Reader(
            first_name="John",
            last_name="Doe",
            email=Email("john@example.com"),
        )

        session.add_all(
            [
                BookModel(
                    id=book.id,
                    title=book.title,
                    author=book.author,
                    isbn=None,
                    is_archived=False,
                ),
                ReaderModel(
                    id=reader.id,
                    first_name=reader.first_name,
                    last_name=reader.last_name,
                    email=str(reader.email),
                    is_archived=False,
                ),
            ]
        )
        session.commit()

        loan = Loan(
            book=book,
            reader=reader,
            period=LoanPeriod(
                start_date=date(2026, 12, 1),
                due_date=date(2026, 12, 31),
            ),
        )

        repository = LoanRepositorySqlAlchemy(session)
        repository.add(loan)
        session.commit()

        returned_at = date(2026, 12, 15)
        loan.return_book(returned_at)

        repository.update(loan)
        session.commit()

        session.expire_all()

        updated_loan = repository.get_by_id(loan.id)

        assert updated_loan is not None
        assert updated_loan.returned_at == returned_at
        assert updated_loan.is_returned is True

    database.dispose()


def test_update_raises_lookup_error_when_loan_does_not_exist() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        book = Book(title="Clean Code", author="Robert C. Martin")
        reader = Reader(
            first_name="John",
            last_name="Doe",
            email=Email("john@example.com"),
        )
        loan = Loan(
            book=book,
            reader=reader,
            period=LoanPeriod(
                start_date=date(2026, 12, 1),
                due_date=date(2026, 12, 31),
            ),
        )

        repository = LoanRepositorySqlAlchemy(session)

        with pytest.raises(LookupError, match="not found"):
            repository.update(loan)

    database.dispose()
