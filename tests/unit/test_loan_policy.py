from datetime import date

import pytest

from libracore.domain.entities.book import Book
from libracore.domain.entities.loan import Loan
from libracore.domain.entities.reader import Reader
from libracore.domain.exceptions.archived_entity_error import ArchivedEntityError
from libracore.domain.exceptions.book_not_available_error import (
    BookNotAvailableError,
)
from libracore.domain.exceptions.invalid_loan_error import InvalidLoanError
from libracore.domain.services.loan_policy import LoanPolicy
from libracore.domain.value_objects.email import Email
from libracore.domain.value_objects.loan_period import LoanPeriod


def test_policy_accepts_period_within_default_limit() -> None:
    policy = LoanPolicy()
    period = LoanPeriod(
        start_date=date(2026, 1, 1),
        due_date=date(2026, 1, 30),
    )

    assert policy.is_valid(period) is True


def test_policy_accepts_period_at_default_limit() -> None:
    policy = LoanPolicy()
    period = LoanPeriod(
        start_date=date(2026, 1, 1),
        due_date=date(2026, 1, 31),
    )

    assert policy.is_valid(period) is True


def test_policy_rejects_period_exceeding_default_limit() -> None:
    policy = LoanPolicy()
    period = LoanPeriod(
        start_date=date(2026, 1, 1),
        due_date=date(2026, 2, 1),
    )

    assert policy.is_valid(period) is False


def test_policy_supports_custom_maximum_duration() -> None:
    policy = LoanPolicy(max_loan_days=14)
    period = LoanPeriod(
        start_date=date(2026, 1, 1),
        due_date=date(2026, 1, 15),
    )

    assert policy.is_valid(period) is True


def test_policy_rejects_custom_limit_exceeded() -> None:
    policy = LoanPolicy(max_loan_days=14)
    period = LoanPeriod(
        start_date=date(2026, 1, 1),
        due_date=date(2026, 1, 16),
    )

    assert policy.is_valid(period) is False


@pytest.mark.parametrize("max_loan_days", [0, -1])
def test_policy_rejects_invalid_maximum_duration(
    max_loan_days: int,
) -> None:
    with pytest.raises(ValueError):
        LoanPolicy(max_loan_days=max_loan_days)


@pytest.fixture
def policy() -> LoanPolicy:
    return LoanPolicy(max_loan_days=30)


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
def period() -> LoanPeriod:
    return LoanPeriod(
        start_date=date(2026, 1, 1),
        due_date=date(2026, 1, 31),
    )


def test_can_borrow_with_valid_data(
    policy: LoanPolicy,
    book: Book,
    reader: Reader,
    period: LoanPeriod,
) -> None:
    assert policy.can_borrow(book, reader, period, [])


def test_cannot_borrow_archived_book(
    policy: LoanPolicy,
    book: Book,
    reader: Reader,
    period: LoanPeriod,
) -> None:
    book.archive()

    assert not policy.can_borrow(book, reader, period, [])


def test_cannot_borrow_for_archived_reader(
    policy: LoanPolicy,
    book: Book,
    reader: Reader,
    period: LoanPeriod,
) -> None:
    reader.archive()

    assert not policy.can_borrow(book, reader, period, [])


def test_cannot_borrow_book_with_active_loan(
    policy: LoanPolicy,
    book: Book,
    reader: Reader,
    period: LoanPeriod,
) -> None:
    active_loan = Loan(book=book, reader=reader, period=period)

    assert not policy.can_borrow(
        book,
        reader,
        period,
        [active_loan],
    )


def test_can_borrow_book_with_returned_loan(
    policy: LoanPolicy,
    book: Book,
    reader: Reader,
    period: LoanPeriod,
) -> None:
    returned_loan = Loan(book=book, reader=reader, period=period)
    returned_loan.return_book(date(2026, 1, 15))

    assert policy.can_borrow(
        book,
        reader,
        period,
        [returned_loan],
    )


def test_cannot_borrow_with_period_exceeding_policy(
    policy: LoanPolicy,
    book: Book,
    reader: Reader,
) -> None:
    long_period = LoanPeriod(
        start_date=date(2026, 1, 1),
        due_date=date(2026, 2, 2),
    )

    assert not policy.can_borrow(book, reader, long_period, [])


def test_validate_borrow_accepts_valid_data(
    policy: LoanPolicy,
    book: Book,
    reader: Reader,
    period: LoanPeriod,
) -> None:
    policy.validate_borrow(book, reader, period, [])


def test_validate_borrow_rejects_archived_book(
    policy: LoanPolicy,
    book: Book,
    reader: Reader,
    period: LoanPeriod,
) -> None:
    book.archive()

    with pytest.raises(ArchivedEntityError):
        policy.validate_borrow(book, reader, period, [])


def test_validate_borrow_rejects_archived_reader(
    policy: LoanPolicy,
    book: Book,
    reader: Reader,
    period: LoanPeriod,
) -> None:
    reader.archive()

    with pytest.raises(ArchivedEntityError):
        policy.validate_borrow(book, reader, period, [])


def test_validate_borrow_rejects_book_with_active_loan(
    policy: LoanPolicy,
    book: Book,
    reader: Reader,
    period: LoanPeriod,
) -> None:
    active_loan = Loan(book=book, reader=reader, period=period)

    with pytest.raises(BookNotAvailableError):
        policy.validate_borrow(
            book,
            reader,
            period,
            [active_loan],
        )


def test_validate_borrow_rejects_excessive_loan_period(
    policy: LoanPolicy,
    book: Book,
    reader: Reader,
) -> None:
    long_period = LoanPeriod(
        start_date=date(2026, 1, 1),
        due_date=date(2026, 2, 2),
    )

    with pytest.raises(InvalidLoanError):
        policy.validate_borrow(book, reader, long_period, [])
