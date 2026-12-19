from collections.abc import Callable

from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.book import Book
from libracore.domain.value_objects.isbn import ISBN


class CreateBook:
    """Use case responsible for creating a book."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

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

        with self._unit_of_work_factory() as uow:
            uow.books.add(book)
            uow.commit()

        return book
