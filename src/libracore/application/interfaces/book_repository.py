from typing import Protocol
from uuid import UUID

from libracore.domain.entities.book import Book


class BookRepository(Protocol):
    """Contract for book persistence operations."""

    def add(self, book: Book) -> None:
        """Add a new book."""

    def get_by_id(self, book_id: UUID) -> Book | None:
        """Retrieve a book by its identifier."""

    def get_all(self) -> list[Book]:
        """Retrieve all books."""

    def update(self, book: Book) -> None:
        """Update an existing book."""

    def delete(self, book_id: UUID) -> None:
        """Delete a book by its identifier."""

    def search(self, query: str) -> list[Book]:
        """Search books by title or author."""
