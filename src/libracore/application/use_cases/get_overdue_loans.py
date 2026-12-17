from libracore.application.interfaces.clock import Clock
from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.domain.entities.loan import Loan


class GetOverdueLoans:
    """Retrieve all overdue loans."""

    def __init__(
        self,
        loan_repository: LoanRepository,
        clock: Clock,
    ) -> None:
        self.loan_repository = loan_repository
        self.clock = clock

    def execute(self) -> list[Loan]:
        """Return all overdue loans as of today."""
        return self.loan_repository.get_overdue(self.clock.today())
