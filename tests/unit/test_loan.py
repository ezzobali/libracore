from datetime import date
from uuid import UUID

import pytest

from libracore.domain.entities.book import Book
from libracore.domain.entities.loan import Loan
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email
from libracore.domain.value_objects.loan_period import LoanPeriod


@pytest.fixture
def book() -> Book:
    return Book(title="Clean Code", author="Robert C. Martin")


@pytest.fixture
def reader() -> Reader:
    return Reader(
        first_name="Alice",
        last_name="Martin",
        email=Email("alice@example.com"),
    )


@pytest.fixture
def loan_period() -> LoanPeriod:
    return LoanPeriod(
        start_date=date(2026, 1, 1),
        due_date=date(2026, 1, 31),
    )


@pytest.fixture
def loan(book: Book, reader: Reader, loan_period: LoanPeriod) -> Loan:
    return Loan(book=book, reader=reader, period=loan_period)


def test_loan_is_created_with_default_values(loan: Loan) -> None:
    assert isinstance(loan.id, UUID)
    assert loan.book.title == "Clean Code"
    assert loan.reader.first_name == "Alice"
    assert loan.period.start_date == date(2026, 1, 1)
    assert loan.returned_at is None
    assert loan.is_returned is False


def test_loan_generates_unique_ids(
    book: Book,
    reader: Reader,
    loan_period: LoanPeriod,
) -> None:
    first_loan = Loan(book=book, reader=reader, period=loan_period)
    second_loan = Loan(book=book, reader=reader, period=loan_period)

    assert first_loan.id != second_loan.id


def test_loan_can_be_returned(loan: Loan) -> None:
    loan.return_book(date(2026, 1, 15))

    assert loan.is_returned is True
    assert loan.returned_at == date(2026, 1, 15)


def test_loan_cannot_be_returned_twice(loan: Loan) -> None:
    loan.return_book(date(2026, 1, 15))

    with pytest.raises(ValueError):
        loan.return_book(date(2026, 1, 20))


def test_loan_rejects_return_before_start_date(loan: Loan) -> None:
    with pytest.raises(ValueError):
        loan.return_book(date(2025, 12, 31))


def test_active_loan_is_overdue_after_due_date(loan: Loan) -> None:
    assert loan.is_overdue(date(2026, 2, 1)) is True


def test_active_loan_is_not_overdue_on_due_date(loan: Loan) -> None:
    assert loan.is_overdue(date(2026, 1, 31)) is False


def test_returned_loan_is_not_overdue(loan: Loan) -> None:
    loan.return_book(date(2026, 1, 20))

    assert loan.is_overdue(date(2026, 2, 1)) is False


def test_loan_is_not_overdue_before_due_date(loan: Loan) -> None:
    assert loan.is_overdue(date(2026, 1, 15)) is False
