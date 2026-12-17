from uuid import UUID

from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.domain.entities.loan import Loan


class GetBookLoanHistory:
    """Retrieve the loan history of a book."""

    def __init__(self, loan_repository: LoanRepository) -> None:
        self.loan_repository = loan_repository

    def execute(self, book_id: UUID) -> list[Loan]:
        """Return all loans associated with a book."""
        return self.loan_repository.get_history_by_book_id(book_id)
