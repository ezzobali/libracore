from collections.abc import Callable

from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.loan import Loan


class ListLoans:
    """Retrieve all loans."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

    def execute(self) -> list[Loan]:
        """Return all loans."""
        with self._unit_of_work_factory() as uow:
            return uow.loans.get_all()
