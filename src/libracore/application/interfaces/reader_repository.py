from typing import Protocol
from uuid import UUID

from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


class ReaderRepository(Protocol):
    """Contract for reader persistence operations."""

    def add(self, reader: Reader) -> None:
        """Add a new reader."""

    def get_by_id(self, reader_id: UUID) -> Reader | None:
        """Retrieve a reader by its identifier."""

    def get_all(self) -> list[Reader]:
        """Retrieve all readers."""

    def update(self, reader: Reader) -> None:
        """Update an existing reader."""

    def delete(self, reader_id: UUID) -> None:
        """Delete a reader by its identifier."""

    def get_by_email(self, email: Email) -> Reader | None:
        """Retrieve a reader by email address."""
