from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


class SearchReaders:
    """Use case responsible for retrieving a reader by email."""

    def __init__(self, reader_repository: ReaderRepository) -> None:
        self._reader_repository = reader_repository

    def execute(self, email: Email) -> Reader | None:
        return self._reader_repository.get_by_email(email)
