from libracore.application.interfaces.book_repository import BookRepository
from libracore.domain.entities.book import Book


class SearchBooks:
    """Use case responsible for searching books."""

    def __init__(self, book_repository: BookRepository) -> None:
        self._book_repository = book_repository

    def execute(self, query: str) -> list[Book]:
        normalized_query = query.strip()

        if not normalized_query:
            raise ValueError("Search query cannot be empty.")

        return self._book_repository.search(normalized_query)
