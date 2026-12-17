from uuid import UUID

from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.domain.entities.loan import Loan


class GetReaderLoanHistory:
    """Retrieve the loan history of a reader."""

    def __init__(self, loan_repository: LoanRepository) -> None:
        self.loan_repository = loan_repository

    def execute(self, reader_id: UUID) -> list[Loan]:
        """Return all loans associated with a reader."""
        return self.loan_repository.get_history_by_reader_id(reader_id)
