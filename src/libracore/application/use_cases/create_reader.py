from collections.abc import Callable

from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


class CreateReader:
    """Use case responsible for creating a reader."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

    def execute(
        self,
        first_name: str,
        last_name: str,
        email: str,
    ) -> Reader:
        reader = Reader(
            first_name=first_name,
            last_name=last_name,
            email=Email(email),
        )

        with self._unit_of_work_factory() as uow:
            uow.readers.add(reader)
            uow.commit()

        return reader
