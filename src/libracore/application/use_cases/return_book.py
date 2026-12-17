from uuid import UUID

from libracore.application.exceptions.loan_not_found_error import LoanNotFoundError
from libracore.application.interfaces.clock import Clock
from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.domain.entities.loan import Loan


class ReturnBook:
    """Return a borrowed book."""

    def __init__(
        self,
        loan_repository: LoanRepository,
        clock: Clock,
    ) -> None:
        self.loan_repository = loan_repository
        self.clock = clock

    def execute(self, loan_id: UUID) -> Loan:
        """Return a loan and persist the updated state."""
        loan = self.loan_repository.get_by_id(loan_id)

        if loan is None:
            raise LoanNotFoundError(f"Loan with id {loan_id} was not found.")

        loan.return_book(self.clock.today())
        self.loan_repository.update(loan)

        return loan
