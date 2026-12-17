from uuid import UUID

from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.domain.entities.reader import Reader


class GetReaderById:
    """Use case responsible for retrieving a reader by identifier."""

    def __init__(self, reader_repository: ReaderRepository) -> None:
        self._reader_repository = reader_repository

    def execute(self, reader_id: UUID) -> Reader | None:
        return self._reader_repository.get_by_id(reader_id)
