from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.domain.entities.reader import Reader


class ListReaders:
    """Use case responsible for retrieving all readers."""

    def __init__(self, reader_repository: ReaderRepository) -> None:
        self._reader_repository = reader_repository

    def execute(self) -> list[Reader]:
        return self._reader_repository.get_all()
