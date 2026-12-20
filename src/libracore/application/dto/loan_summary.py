from dataclasses import dataclass
from datetime import date
from uuid import UUID


@dataclass(frozen=True, slots=True)
class LoanSummary:
    """Immutable summary of a loan for presentation purposes."""

    loan_id: UUID
    book_title: str
    reader_name: str
    start_date: date
    due_date: date
