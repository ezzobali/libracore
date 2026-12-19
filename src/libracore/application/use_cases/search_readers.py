from collections.abc import Callable

from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


class SearchReaders:
    """Use case responsible for retrieving a reader by email."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

    def execute(self, email: Email) -> Reader | None:
        with self._unit_of_work_factory() as uow:
            return uow.readers.get_by_email(email)
