from datetime import date
from unittest.mock import create_autospec
from uuid import uuid4

import pytest

from libracore.application.exceptions.book_not_found_error import (
    BookNotFoundError,
)
from libracore.application.exceptions.reader_not_found_error import (
    ReaderNotFoundError,
)
from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.interfaces.clock import Clock
from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.use_cases.create_loan import CreateLoan
from libracore.domain.entities.book import Book
from libracore.domain.entities.loan import Loan
from libracore.domain.entities.reader import Reader
from libracore.domain.exceptions.archived_entity_error import ArchivedEntityError
from libracore.domain.exceptions.book_not_available_error import (
    BookNotAvailableError,
)
from libracore.domain.services.loan_policy import LoanPolicy
from libracore.domain.value_objects.email import Email
from libracore.domain.value_objects.loan_period import LoanPeriod


@pytest.fixture
def book_repository():
    return create_autospec(BookRepository, instance=True)


@pytest.fixture
def reader_repository():
    return create_autospec(ReaderRepository, instance=True)


@pytest.fixture
def loan_repository():
    return create_autospec(LoanRepository, instance=True)


@pytest.fixture
def clock():
    mock = create_autospec(Clock, instance=True)
    mock.today.return_value = date(2026, 12, 17)
    return mock


@pytest.fixture
def loan_policy():
    return LoanPolicy(max_loan_days=30)


@pytest.fixture
def create_loan(
    book_repository,
    reader_repository,
    loan_repository,
    loan_policy,
    clock,
):
    return CreateLoan(
        book_repository,
        reader_repository,
        loan_repository,
        loan_policy,
        clock,
    )


def test_creates_loan_successfully(
    create_loan,
    book_repository,
    reader_repository,
    loan_repository,
):
    book = Book(title="Clean Code", author="Robert C. Martin")
    reader = Reader(
        first_name="John",
        last_name="Doe",
        email=Email("john@example.com"),
    )

    book_repository.get_by_id.return_value = book
    reader_repository.get_by_id.return_value = reader
    loan_repository.get_active_by_book_id.return_value = None

    result = create_loan.execute(book.id, reader.id)

    assert isinstance(result, Loan)
    assert result.book == book
    assert result.reader == reader
    assert result.period.start_date == date(2026, 12, 17)
    assert result.period.due_date == date(2027, 1, 16)
    assert result.returned_at is None

    loan_repository.add.assert_called_once_with(result)


def test_rejects_nonexistent_book(
    create_loan,
    book_repository,
    loan_repository,
):
    book_repository.get_by_id.return_value = None

    with pytest.raises(BookNotFoundError):
        create_loan.execute(uuid4(), uuid4())

    loan_repository.add.assert_not_called()


def test_rejects_nonexistent_reader(
    create_loan,
    book_repository,
    reader_repository,
    loan_repository,
):
    book = Book(title="Clean Code", author="Robert C. Martin")
    book_repository.get_by_id.return_value = book
    reader_repository.get_by_id.return_value = None

    with pytest.raises(ReaderNotFoundError):
        create_loan.execute(book.id, uuid4())

    loan_repository.add.assert_not_called()


def test_rejects_archived_book(
    create_loan,
    book_repository,
    reader_repository,
    loan_repository,
):
    book = Book(title="Clean Code", author="Robert C. Martin")
    book.archive()

    reader = Reader(
        first_name="John",
        last_name="Doe",
        email=Email("john@example.com"),
    )

    book_repository.get_by_id.return_value = book
    reader_repository.get_by_id.return_value = reader
    loan_repository.get_active_by_book_id.return_value = None

    with pytest.raises(ArchivedEntityError):
        create_loan.execute(book.id, reader.id)

    loan_repository.add.assert_not_called()


def test_rejects_archived_reader(
    create_loan,
    book_repository,
    reader_repository,
    loan_repository,
):
    book = Book(title="Clean Code", author="Robert C. Martin")

    reader = Reader(
        first_name="John",
        last_name="Doe",
        email=Email("john@example.com"),
    )
    reader.archive()

    book_repository.get_by_id.return_value = book
    reader_repository.get_by_id.return_value = reader
    loan_repository.get_active_by_book_id.return_value = None

    with pytest.raises(ArchivedEntityError):
        create_loan.execute(book.id, reader.id)

    loan_repository.add.assert_not_called()


def test_rejects_book_with_active_loan(
    create_loan,
    book_repository,
    reader_repository,
    loan_repository,
):
    book = Book(title="Clean Code", author="Robert C. Martin")
    reader = Reader(
        first_name="John",
        last_name="Doe",
        email=Email("john@example.com"),
    )

    existing_loan = Loan(
        book=book,
        reader=reader,
        period=LoanPeriod(
            start_date=date(2026, 12, 1),
            due_date=date(2026, 12, 31),
        ),
    )

    book_repository.get_by_id.return_value = book
    reader_repository.get_by_id.return_value = reader
    loan_repository.get_active_by_book_id.return_value = existing_loan

    with pytest.raises(BookNotAvailableError):
        create_loan.execute(book.id, reader.id)

    loan_repository.add.assert_not_called()
