from collections.abc import Callable
from uuid import UUID

from libracore.application.exceptions.loan_not_found_error import LoanNotFoundError
from libracore.application.interfaces.clock import Clock
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.loan import Loan


class ReturnBook:
    """Return a borrowed book."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
        clock: Clock,
    ) -> None:
        self.unit_of_work_factory = unit_of_work_factory
        self.clock = clock

    def execute(self, loan_id: UUID) -> Loan:
        """Return a loan and persist the updated state."""
        with self.unit_of_work_factory() as uow:
            loan = uow.loans.get_by_id(loan_id)

            if loan is None:
                raise LoanNotFoundError(f"Loan with id {loan_id} was not found.")

            loan.return_book(self.clock.today())
            uow.loans.update(loan)
            uow.commit()

            return loan
