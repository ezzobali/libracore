from libracore.application.interfaces.book_repository import BookRepository
from libracore.domain.entities.book import Book


class ListBooks:
    """Use case responsible for retrieving all books."""

    def __init__(self, book_repository: BookRepository) -> None:
        self._book_repository = book_repository

    def execute(self) -> list[Book]:
        return self._book_repository.get_all()
