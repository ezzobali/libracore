from uuid import UUID

from libracore.application.exceptions.reader_not_found_error import (
    ReaderNotFoundError,
)
from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.domain.entities.reader import Reader


class RestoreReader:
    """Use case responsible for restoring an archived reader."""

    def __init__(self, reader_repository: ReaderRepository) -> None:
        self._reader_repository = reader_repository

    def execute(self, reader_id: UUID) -> Reader:
        reader = self._reader_repository.get_by_id(reader_id)

        if reader is None:
            raise ReaderNotFoundError(f"Reader with id {reader_id} was not found.")

        reader.restore()
        self._reader_repository.update(reader)

        return reader
