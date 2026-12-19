from collections.abc import Callable
from uuid import UUID

from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.loan import Loan


class GetLoanById:
    """Retrieve a loan by its unique identifier."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

    def execute(self, loan_id: UUID) -> Loan | None:
        """Return the loan if found, otherwise None."""
        with self._unit_of_work_factory() as uow:
            return uow.loans.get_by_id(loan_id)
