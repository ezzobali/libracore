from collections.abc import Callable
from uuid import UUID

from libracore.application.exceptions.reader_not_found_error import (
    ReaderNotFoundError,
)
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.reader import Reader


class RestoreReader:
    """Use case responsible for restoring an archived reader."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

    def execute(self, reader_id: UUID) -> Reader:
        with self._unit_of_work_factory() as uow:
            reader = uow.readers.get_by_id(reader_id)

            if reader is None:
                raise ReaderNotFoundError(f"Reader with id {reader_id} was not found.")

            reader.restore()
            uow.readers.update(reader)
            uow.commit()

            return reader
