from libracore.application.interfaces.book_repository import BookRepository
from libracore.domain.entities.book import Book
from libracore.domain.value_objects.isbn import ISBN


class CreateBook:
    """Use case responsible for creating a book."""

    def __init__(self, book_repository: BookRepository) -> None:
        self._book_repository = book_repository

    def execute(
        self,
        title: str,
        author: str,
        isbn: ISBN | None = None,
    ) -> Book:
        book = Book(
            title=title,
            author=author,
            isbn=isbn,
        )

        self._book_repository.add(book)

        return book
