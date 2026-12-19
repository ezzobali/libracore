from collections.abc import Callable
from uuid import UUID

from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.loan import Loan


class GetReaderLoanHistory:
    """Retrieve the loan history of a reader."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self.unit_of_work_factory = unit_of_work_factory

    def execute(self, reader_id: UUID) -> list[Loan]:
        """Return all loans associated with a reader."""
        with self.unit_of_work_factory() as uow:
            return uow.loans.get_history_by_reader_id(reader_id)
