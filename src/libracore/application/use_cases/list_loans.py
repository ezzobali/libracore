from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.domain.entities.loan import Loan


class ListLoans:
    """Retrieve all loans."""

    def __init__(self, loan_repository: LoanRepository) -> None:
        self.loan_repository = loan_repository

    def execute(self) -> list[Loan]:
        """Return all loans."""
        return self.loan_repository.get_all()
