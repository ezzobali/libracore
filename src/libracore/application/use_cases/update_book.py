from uuid import UUID

from libracore.application.exceptions.book_not_found_error import (
    BookNotFoundError,
)
from libracore.application.interfaces.book_repository import BookRepository
from libracore.domain.entities.book import Book


class UpdateBook:
    """Use case responsible for updating an existing book."""

    def __init__(self, book_repository: BookRepository) -> None:
        self._book_repository = book_repository

    def execute(
        self,
        book_id: UUID,
        title: str,
        author: str,
    ) -> Book:
        book = self._book_repository.get_by_id(book_id)

        if book is None:
            raise BookNotFoundError(f"Book with id '{book_id}' was not found.")

        book.title = title.strip()
        book.author = author.strip()

        if not book.title:
            raise ValueError("Book title cannot be empty.")

        if not book.author:
            raise ValueError("Book author cannot be empty.")

        self._book_repository.update(book)

        return book
