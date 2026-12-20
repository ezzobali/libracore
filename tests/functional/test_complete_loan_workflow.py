from datetime import date

from libracore.application.interfaces.clock import Clock
from libracore.application.use_cases.create_book import CreateBook
from libracore.application.use_cases.create_loan import CreateLoan
from libracore.application.use_cases.create_reader import CreateReader
from libracore.application.use_cases.return_book import ReturnBook
from libracore.bootstrap import create_application_container
from libracore.config import Settings
from libracore.domain.services.loan_policy import LoanPolicy


class FixedClock(Clock):
    """Provide a deterministic date for functional tests."""

    def today(self) -> date:
        return date(2026, 1, 15)


def test_complete_loan_workflow(tmp_path) -> None:
    """Test the complete book borrowing and return workflow."""

    database_path = tmp_path / "functional.sqlite3"
    settings = Settings(database_url=f"sqlite:///{database_path.as_posix()}")
    container = create_application_container(settings)

    try:
        clock = FixedClock()

        create_book = CreateBook(container.unit_of_work_factory)
        create_reader = CreateReader(container.unit_of_work_factory)
        create_loan = CreateLoan(
            container.unit_of_work_factory,
            LoanPolicy(),
            clock,
        )
        return_book = ReturnBook(
            container.unit_of_work_factory,
            clock,
        )

        # 1. Create a book.
        book = create_book.execute(
            title="Clean Architecture",
            author="Robert C. Martin",
        )

        # 2. Create a reader.
        reader = create_reader.execute(
            first_name="Alice",
            last_name="Martin",
            email="alice@example.com",
        )

        # 3. Create a loan.
        loan = create_loan.execute(book.id, reader.id)

        assert loan.book.id == book.id
        assert loan.reader.id == reader.id
        assert loan.period.start_date == date(2026, 1, 15)
        assert loan.is_returned is False

        # 4. Verify that the book has an active loan.
        with container.unit_of_work_factory() as uow:
            active_loan = uow.loans.get_active_by_book_id(book.id)

        assert active_loan is not None
        assert active_loan.id == loan.id

        # 5. Return the book.
        returned_loan = return_book.execute(loan.id)

        assert returned_loan.is_returned is True

        # 6. Verify that the book is available again.
        with container.unit_of_work_factory() as uow:
            active_loan = uow.loans.get_active_by_book_id(book.id)
            history = uow.loans.get_history_by_book_id(book.id)

        assert active_loan is None
        assert len(history) == 1
        assert history[0].id == loan.id
        assert history[0].is_returned is True

    finally:
        container.close()
