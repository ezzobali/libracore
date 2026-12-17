from datetime import timedelta
from uuid import UUID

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
from libracore.domain.entities.loan import Loan
from libracore.domain.services.loan_policy import LoanPolicy
from libracore.domain.value_objects.loan_period import LoanPeriod


class CreateLoan:
    """Use case responsible for creating a loan."""

    def __init__(
        self,
        book_repository: BookRepository,
        reader_repository: ReaderRepository,
        loan_repository: LoanRepository,
        loan_policy: LoanPolicy,
        clock: Clock,
    ) -> None:
        self._book_repository = book_repository
        self._reader_repository = reader_repository
        self._loan_repository = loan_repository
        self._loan_policy = loan_policy
        self._clock = clock

    def execute(self, book_id: UUID, reader_id: UUID) -> Loan:
        book = self._book_repository.get_by_id(book_id)
        if book is None:
            raise BookNotFoundError(f"Book {book_id} was not found.")

        reader = self._reader_repository.get_by_id(reader_id)
        if reader is None:
            raise ReaderNotFoundError(f"Reader {reader_id} was not found.")

        start_date = self._clock.today()
        due_date = start_date + timedelta(days=self._loan_policy.max_loan_days)
        period = LoanPeriod(start_date=start_date, due_date=due_date)

        active_loan = self._loan_repository.get_active_by_book_id(book_id)
        existing_loans = [active_loan] if active_loan is not None else []

        self._loan_policy.validate_borrow(
            book,
            reader,
            period,
            existing_loans,
        )

        loan = Loan(book=book, reader=reader, period=period)
        self._loan_repository.add(loan)

        return loan
