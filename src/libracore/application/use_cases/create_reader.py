from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


class CreateReader:
    """Use case responsible for creating a reader."""

    def __init__(self, reader_repository: ReaderRepository) -> None:
        self._reader_repository = reader_repository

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

        self._reader_repository.add(reader)

        return reader
