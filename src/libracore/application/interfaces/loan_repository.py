from datetime import date
from typing import Protocol
from uuid import UUID

from libracore.domain.entities.loan import Loan


class LoanRepository(Protocol):
    """Contract for loan persistence operations."""

    def add(self, loan: Loan) -> None:
        """Add a new loan."""

    def get_by_id(self, loan_id: UUID) -> Loan | None:
        """Retrieve a loan by its identifier."""

    def get_all(self) -> list[Loan]:
        """Retrieve all loans."""

    def get_active_by_book_id(self, book_id: UUID) -> Loan | None:
        """Retrieve the active loan for a book."""

    def get_active_by_reader_id(self, reader_id: UUID) -> list[Loan]:
        """Retrieve all active loans for a reader."""

    def get_overdue(self, reference_date: date) -> list[Loan]:
        """Retrieve all overdue loans at a given date."""

    def get_history_by_reader_id(self, reader_id: UUID) -> list[Loan]:
        """Retrieve a reader's loan history."""

    def get_history_by_book_id(self, book_id: UUID) -> list[Loan]:
        """Retrieve a book's loan history."""

    def update(self, loan: Loan) -> None:
        """Update an existing loan."""
