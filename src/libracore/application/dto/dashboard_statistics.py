from dataclasses import dataclass

from libracore.application.dto.loan_summary import LoanSummary


@dataclass(frozen=True, slots=True)
class DashboardStatistics:
    """Immutable statistics displayed on the dashboard."""

    total_books: int
    active_readers: int
    active_loans: int
    overdue_loans: int
    available_books: int
    recent_loans: list[LoanSummary]
    overdue_loan_summaries: list[LoanSummary]
