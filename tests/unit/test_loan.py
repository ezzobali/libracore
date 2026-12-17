from datetime import date, datetime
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


@pytest.mark.parametrize(
    ("field", "invalid_value", "error_message"),
    [
        ("book", "not a book", "Loan book must be a Book entity."),
        ("reader", "not a reader", "Loan reader must be a Reader entity."),
        ("period", "not a period", "Loan period must be a LoanPeriod value object."),
    ],
)
def test_loan_rejects_invalid_entity_types(
    book: Book,
    reader: Reader,
    loan_period: LoanPeriod,
    field: str,
    invalid_value: str,
    error_message: str,
) -> None:
    values = {
        "book": book,
        "reader": reader,
        "period": loan_period,
    }
    values[field] = invalid_value

    with pytest.raises(TypeError, match=error_message):
        Loan(**values)


@pytest.mark.parametrize(
    "invalid_date",
    [
        "2026-01-15",
        datetime(2026, 1, 15),
    ],
)
def test_loan_rejects_invalid_return_date(
    loan: Loan,
    invalid_date: object,
) -> None:
    with pytest.raises(TypeError):
        loan.return_book(invalid_date)


@pytest.mark.parametrize(
    "invalid_date",
    [
        "2026-02-01",
        datetime(2026, 2, 1),
    ],
)
def test_loan_rejects_invalid_reference_date(
    loan: Loan,
    invalid_date: object,
) -> None:
    with pytest.raises(TypeError):
        loan.is_overdue(invalid_date)


def test_loans_with_same_id_are_equal(
    book: Book,
    reader: Reader,
    loan_period: LoanPeriod,
) -> None:
    loan_id = UUID("00000000-0000-0000-0000-000000000001")

    first = Loan(book, reader, loan_period, id=loan_id)
    second = Loan(book, reader, loan_period, id=loan_id)

    assert first == second


def test_loans_with_different_ids_are_not_equal(
    loan: Loan,
    book: Book,
    reader: Reader,
    loan_period: LoanPeriod,
) -> None:
    another = Loan(book, reader, loan_period)

    assert loan != another


def test_loan_is_not_equal_to_another_type(loan: Loan) -> None:
    assert loan.__eq__(object()) is NotImplemented


def test_equal_loans_have_same_hash(
    book: Book,
    reader: Reader,
    loan_period: LoanPeriod,
) -> None:
    loan_id = UUID("00000000-0000-0000-0000-000000000001")

    first = Loan(book, reader, loan_period, id=loan_id)
    second = Loan(book, reader, loan_period, id=loan_id)

    assert hash(first) == hash(second)
