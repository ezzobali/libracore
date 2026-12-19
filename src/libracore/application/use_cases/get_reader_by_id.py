from collections.abc import Callable
from uuid import UUID

from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.reader import Reader


class GetReaderById:
    """Use case responsible for retrieving a reader by identifier."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

    def execute(self, reader_id: UUID) -> Reader | None:
        with self._unit_of_work_factory() as uow:
            return uow.readers.get_by_id(reader_id)
