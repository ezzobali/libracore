from collections.abc import Callable

from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.reader import Reader


class ListReaders:
    """Use case responsible for retrieving all readers."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

    def execute(self) -> list[Reader]:
        with self._unit_of_work_factory() as uow:
            return uow.readers.get_all()
