from uuid import UUID

from libracore.application.exceptions.book_not_found_error import (
    BookNotFoundError,
)
from libracore.application.interfaces.book_repository import BookRepository
from libracore.domain.entities.book import Book


class RestoreBook:
    """Use case responsible for restoring an archived book."""

    def __init__(self, book_repository: BookRepository) -> None:
        self._book_repository = book_repository

    def execute(self, book_id: UUID) -> Book:
        book = self._book_repository.get_by_id(book_id)

        if book is None:
            raise BookNotFoundError(f"Book with id '{book_id}' was not found.")

        book.restore()
        self._book_repository.update(book)

        return book
