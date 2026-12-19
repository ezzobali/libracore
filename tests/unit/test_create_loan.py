from datetime import date
from unittest.mock import Mock, create_autospec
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
from libracore.application.interfaces.unit_of_work import UnitOfWork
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
def unit_of_work():
    uow = create_autospec(UnitOfWork, instance=True)
    uow.__enter__.return_value = uow
    uow.books = create_autospec(BookRepository, instance=True)
    uow.readers = create_autospec(ReaderRepository, instance=True)
    uow.loans = create_autospec(LoanRepository, instance=True)
    return uow


@pytest.fixture
def unit_of_work_factory(unit_of_work):
    return Mock(return_value=unit_of_work)


@pytest.fixture
def clock():
    mock = create_autospec(Clock, instance=True)
    mock.today.return_value = date(2026, 12, 17)
    return mock


@pytest.fixture
def loan_policy():
    return LoanPolicy(max_loan_days=30)


@pytest.fixture
def create_loan(unit_of_work_factory, loan_policy, clock):
    return CreateLoan(unit_of_work_factory, loan_policy, clock)


def test_creates_loan_successfully(unit_of_work, create_loan):
    book = Book(title="Clean Code", author="Robert C. Martin")
    reader = Reader("John", "Doe", Email("john@example.com"))

    unit_of_work.books.get_by_id.return_value = book
    unit_of_work.readers.get_by_id.return_value = reader
    unit_of_work.loans.get_active_by_book_id.return_value = None

    result = create_loan.execute(book.id, reader.id)

    assert isinstance(result, Loan)
    assert result.book == book
    assert result.reader == reader
    assert result.period.start_date == date(2026, 12, 17)
    assert result.period.due_date == date(2027, 1, 16)
    assert result.returned_at is None

    unit_of_work.loans.add.assert_called_once_with(result)
    unit_of_work.commit.assert_called_once()


def test_rejects_nonexistent_book(unit_of_work, create_loan):
    unit_of_work.books.get_by_id.return_value = None

    with pytest.raises(BookNotFoundError):
        create_loan.execute(uuid4(), uuid4())

    unit_of_work.loans.add.assert_not_called()
    unit_of_work.commit.assert_not_called()


def test_rejects_nonexistent_reader(unit_of_work, create_loan):
    book = Book(title="Clean Code", author="Robert C. Martin")
    unit_of_work.books.get_by_id.return_value = book
    unit_of_work.readers.get_by_id.return_value = None

    with pytest.raises(ReaderNotFoundError):
        create_loan.execute(book.id, uuid4())

    unit_of_work.loans.add.assert_not_called()
    unit_of_work.commit.assert_not_called()


def test_rejects_archived_book(unit_of_work, create_loan):
    book = Book(title="Clean Code", author="Robert C. Martin")
    book.archive()
    reader = Reader("John", "Doe", Email("john@example.com"))

    unit_of_work.books.get_by_id.return_value = book
    unit_of_work.readers.get_by_id.return_value = reader
    unit_of_work.loans.get_active_by_book_id.return_value = None

    with pytest.raises(ArchivedEntityError):
        create_loan.execute(book.id, reader.id)

    unit_of_work.loans.add.assert_not_called()
    unit_of_work.commit.assert_not_called()


def test_rejects_archived_reader(unit_of_work, create_loan):
    book = Book(title="Clean Code", author="Robert C. Martin")
    reader = Reader("John", "Doe", Email("john@example.com"))
    reader.archive()

    unit_of_work.books.get_by_id.return_value = book
    unit_of_work.readers.get_by_id.return_value = reader
    unit_of_work.loans.get_active_by_book_id.return_value = None

    with pytest.raises(ArchivedEntityError):
        create_loan.execute(book.id, reader.id)

    unit_of_work.loans.add.assert_not_called()
    unit_of_work.commit.assert_not_called()


def test_rejects_book_with_active_loan(unit_of_work, create_loan):
    book = Book(title="Clean Code", author="Robert C. Martin")
    reader = Reader("John", "Doe", Email("john@example.com"))

    existing_loan = Loan(
        book=book,
        reader=reader,
        period=LoanPeriod(
            start_date=date(2026, 12, 1),
            due_date=date(2026, 12, 31),
        ),
    )

    unit_of_work.books.get_by_id.return_value = book
    unit_of_work.readers.get_by_id.return_value = reader
    unit_of_work.loans.get_active_by_book_id.return_value = existing_loan

    with pytest.raises(BookNotAvailableError):
        create_loan.execute(book.id, reader.id)

    unit_of_work.loans.add.assert_not_called()
    unit_of_work.commit.assert_not_called()
