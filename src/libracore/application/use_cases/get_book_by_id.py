from uuid import UUID

from libracore.application.interfaces.book_repository import BookRepository
from libracore.domain.entities.book import Book


class GetBookById:
    """Use case responsible for retrieving a book by its identifier."""

    def __init__(self, book_repository: BookRepository) -> None:
        self._book_repository = book_repository

    def execute(self, book_id: UUID) -> Book | None:
        return self._book_repository.get_by_id(book_id)
