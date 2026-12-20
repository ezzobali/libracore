from datetime import date
from unittest.mock import Mock

from libracore.application.use_cases.dashboard.get_dashboard_statistics import (
    GetDashboardStatistics,
)
from libracore.domain.entities.book import Book
from libracore.domain.entities.loan import Loan
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email
from libracore.domain.value_objects.loan_period import LoanPeriod


def create_loan(
    book: Book,
    reader: Reader,
    start_date: date,
    due_date: date,
) -> Loan:
    return Loan(
        book=book,
        reader=reader,
        period=LoanPeriod(
            start_date=start_date,
            due_date=due_date,
        ),
    )


def create_use_case(
    books: list[Book],
    readers: list[Reader],
    loans: list[Loan],
    today: date,
) -> GetDashboardStatistics:
    book_repository = Mock()
    book_repository.get_all.return_value = books

    reader_repository = Mock()
    reader_repository.get_all.return_value = readers

    loan_repository = Mock()
    loan_repository.get_all.return_value = loans

    unit_of_work = Mock()
    unit_of_work.__enter__ = Mock(return_value=unit_of_work)
    unit_of_work.__exit__ = Mock(return_value=None)

    unit_of_work.books = book_repository
    unit_of_work.readers = reader_repository
    unit_of_work.loans = loan_repository

    clock = Mock()
    clock.today.return_value = today

    return GetDashboardStatistics(
        unit_of_work_factory=lambda: unit_of_work,
        clock=clock,
    )


def test_get_dashboard_statistics_calculates_metrics() -> None:
    today = date(2026, 12, 19)

    available_book = Book("Clean Code", "Robert Martin")
    borrowed_book = Book("Python", "Mark Lutz")
    overdue_book = Book("Domain-Driven Design", "Eric Evans")

    archived_book = Book("Archived", "Unknown")
    archived_book.archive()

    active_reader = Reader(
        "Alice",
        "Dupont",
        Email("alice@example.com"),
    )

    archived_reader = Reader(
        "Thomas",
        "Bernard",
        Email("thomas@example.com"),
    )
    archived_reader.archive()

    active_loan = create_loan(
        borrowed_book,
        active_reader,
        date(2026, 12, 1),
        date(2026, 12, 30),
    )

    overdue_loan = create_loan(
        overdue_book,
        active_reader,
        date(2026, 11, 1),
        date(2026, 12, 10),
    )

    use_case = create_use_case(
        books=[
            available_book,
            borrowed_book,
            overdue_book,
            archived_book,
        ],
        readers=[active_reader, archived_reader],
        loans=[active_loan, overdue_loan],
        today=today,
    )

    result = use_case.execute()

    assert result.total_books == 3
    assert result.active_readers == 1
    assert result.active_loans == 2
    assert result.overdue_loans == 1
    assert result.available_books == 1
    assert len(result.recent_loans) == 2
    assert len(result.overdue_loan_summaries) == 1


def test_recent_loans_are_sorted_by_start_date_descending() -> None:
    today = date(2026, 12, 19)

    reader = Reader("Alice", "Dupont", Email("alice@example.com"))

    book_one = Book("Book One", "Author One")
    book_two = Book("Book Two", "Author Two")
    book_three = Book("Book Three", "Author Three")

    oldest_loan = create_loan(
        book_one,
        reader,
        date(2026, 12, 1),
        date(2026, 12, 30),
    )

    newest_loan = create_loan(
        book_two,
        reader,
        date(2026, 12, 15),
        date(2027, 1, 14),
    )

    middle_loan = create_loan(
        book_three,
        reader,
        date(2026, 12, 10),
        date(2027, 1, 9),
    )

    use_case = create_use_case(
        books=[book_one, book_two, book_three],
        readers=[reader],
        loans=[oldest_loan, newest_loan, middle_loan],
        today=today,
    )

    result = use_case.execute()

    assert [loan.book_title for loan in result.recent_loans] == [
        "Book Two",
        "Book Three",
        "Book One",
    ]


def test_returned_overdue_loan_is_excluded_from_active_and_overdue() -> None:
    today = date(2026, 12, 19)

    book = Book("Clean Code", "Robert Martin")
    reader = Reader("Alice", "Dupont", Email("alice@example.com"))

    returned_loan = create_loan(
        book,
        reader,
        date(2026, 11, 1),
        date(2026, 11, 30),
    )
    returned_loan.return_book(date(2026, 12, 5))

    use_case = create_use_case(
        books=[book],
        readers=[reader],
        loans=[returned_loan],
        today=today,
    )

    result = use_case.execute()

    assert result.active_loans == 0
    assert result.overdue_loans == 0
    assert result.available_books == 1
    # L'emprunt retourné reste visible dans l'historique récent.
    assert len(result.recent_loans) == 1
    assert result.recent_loans[0].book_title == "Clean Code"

    # Il ne compte ni comme emprunt actif ni comme retard.
    assert result.active_loans == 0
    assert result.overdue_loans == 0
    assert result.available_books == 1
    assert result.overdue_loan_summaries == []


def test_dashboard_statistics_with_empty_library() -> None:
    use_case = create_use_case(
        books=[],
        readers=[],
        loans=[],
        today=date(2026, 12, 19),
    )

    result = use_case.execute()

    assert result.total_books == 0
    assert result.active_readers == 0
    assert result.active_loans == 0
    assert result.overdue_loans == 0
    assert result.available_books == 0
    assert result.recent_loans == []
    assert result.overdue_loan_summaries == []


def test_recent_loans_are_limited_to_five() -> None:
    today = date(2026, 12, 19)

    book = Book(title="Clean Code", author="Robert C. Martin")
    reader = Reader(
        first_name="Alice",
        last_name="Dupont",
        email=Email("alice@example.com"),
    )

    loans = [
        create_loan(
            book=book,
            reader=reader,
            start_date=date(2026, 12, day),
            due_date=date(2027, 1, 10),
        )
        for day in range(1, 8)
    ]

    use_case = create_use_case(
        books=[book],
        readers=[reader],
        loans=loans,
        today=today,
    )

    result = use_case.execute()

    assert len(result.recent_loans) == 5
    assert result.recent_loans[0].start_date == date(2026, 12, 7)
    assert result.recent_loans[-1].start_date == date(2026, 12, 3)


def test_loan_due_today_is_not_overdue() -> None:
    today = date(2026, 12, 19)

    book = Book(title="Clean Code", author="Robert C. Martin")
    reader = Reader(
        first_name="Alice",
        last_name="Dupont",
        email=Email("alice@example.com"),
    )

    loan = create_loan(
        book=book,
        reader=reader,
        start_date=date(2026, 12, 1),
        due_date=today,
    )

    use_case = create_use_case(
        books=[book],
        readers=[reader],
        loans=[loan],
        today=today,
    )

    result = use_case.execute()

    assert result.active_loans == 1
    assert result.overdue_loans == 0
    assert len(result.overdue_loan_summaries) == 0
