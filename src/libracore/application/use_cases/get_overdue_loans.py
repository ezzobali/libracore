from collections.abc import Callable

from libracore.application.interfaces.clock import Clock
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.loan import Loan


class GetOverdueLoans:
    """Retrieve all overdue loans."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
        clock: Clock,
    ) -> None:
        self.unit_of_work_factory = unit_of_work_factory
        self.clock = clock

    def execute(self) -> list[Loan]:
        """Return all overdue loans as of today."""
        with self.unit_of_work_factory() as uow:
            return uow.loans.get_overdue(self.clock.today())
