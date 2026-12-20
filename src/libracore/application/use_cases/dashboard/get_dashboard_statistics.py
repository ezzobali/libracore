from collections.abc import Callable

from libracore.application.dto.dashboard_statistics import DashboardStatistics
from libracore.application.dto.loan_summary import LoanSummary
from libracore.application.interfaces.clock import Clock
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.loan import Loan


class GetDashboardStatistics:
    """Retrieve aggregated statistics for the library dashboard."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
        clock: Clock,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._clock = clock

    def execute(self) -> DashboardStatistics:
        today = self._clock.today()

        with self._unit_of_work_factory() as uow:
            books = uow.books.get_all()
            readers = uow.readers.get_all()
            loans = uow.loans.get_all()

        active_books = [book for book in books if not book.is_archived]
        active_readers = [reader for reader in readers if not reader.is_archived]

        active_loans = [loan for loan in loans if not loan.is_returned]
        overdue_loans = [loan for loan in active_loans if loan.is_overdue(today)]

        borrowed_book_ids = {loan.book.id for loan in active_loans}

        available_books = [
            book for book in active_books if book.id not in borrowed_book_ids
        ]

        def to_summary(loan: Loan) -> LoanSummary:
            return LoanSummary(
                loan_id=loan.id,
                book_title=loan.book.title,
                reader_name=f"{loan.reader.first_name} {loan.reader.last_name}",
                start_date=loan.period.start_date,
                due_date=loan.period.due_date,
            )

        recent_loans = sorted(
            loans,
            key=lambda loan: loan.period.start_date,
            reverse=True,
        )[:5]

        return DashboardStatistics(
            total_books=len(active_books),
            active_readers=len(active_readers),
            active_loans=len(active_loans),
            overdue_loans=len(overdue_loans),
            available_books=len(available_books),
            recent_loans=[to_summary(loan) for loan in recent_loans],
            overdue_loan_summaries=[to_summary(loan) for loan in overdue_loans],
        )
