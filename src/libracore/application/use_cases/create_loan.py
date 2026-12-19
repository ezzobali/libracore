from collections.abc import Callable
from datetime import timedelta
from uuid import UUID

from libracore.application.exceptions.book_not_found_error import (
    BookNotFoundError,
)
from libracore.application.exceptions.reader_not_found_error import (
    ReaderNotFoundError,
)
from libracore.application.interfaces.clock import Clock
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.loan import Loan
from libracore.domain.services.loan_policy import LoanPolicy
from libracore.domain.value_objects.loan_period import LoanPeriod


class CreateLoan:
    """Use case responsible for creating a loan."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
        loan_policy: LoanPolicy,
        clock: Clock,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._loan_policy = loan_policy
        self._clock = clock

    def execute(self, book_id: UUID, reader_id: UUID) -> Loan:
        with self._unit_of_work_factory() as uow:
            book = uow.books.get_by_id(book_id)
            if book is None:
                raise BookNotFoundError(f"Book {book_id} was not found.")

            reader = uow.readers.get_by_id(reader_id)
            if reader is None:
                raise ReaderNotFoundError(f"Reader {reader_id} was not found.")

            start_date = self._clock.today()
            due_date = start_date + timedelta(days=self._loan_policy.max_loan_days)
            period = LoanPeriod(
                start_date=start_date,
                due_date=due_date,
            )

            active_loan = uow.loans.get_active_by_book_id(book_id)
            existing_loans = [active_loan] if active_loan is not None else []

            self._loan_policy.validate_borrow(
                book,
                reader,
                period,
                existing_loans,
            )

            loan = Loan(
                book=book,
                reader=reader,
                period=period,
            )
            uow.loans.add(loan)
            uow.commit()

            return loan
