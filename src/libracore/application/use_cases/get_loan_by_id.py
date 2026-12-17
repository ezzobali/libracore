from uuid import UUID

from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.domain.entities.loan import Loan


class GetLoanById:
    """Retrieve a loan by its unique identifier."""

    def __init__(self, loan_repository: LoanRepository) -> None:
        self.loan_repository = loan_repository

    def execute(self, loan_id: UUID) -> Loan | None:
        """Return the loan if found, otherwise None."""
        return self.loan_repository.get_by_id(loan_id)
