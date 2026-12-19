from collections.abc import Callable
from uuid import UUID

from libracore.application.exceptions.book_not_found_error import (
    BookNotFoundError,
)
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.book import Book


class UpdateBook:
    """Use case responsible for updating an existing book."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

    def execute(
        self,
        book_id: UUID,
        title: str,
        author: str,
    ) -> Book:
        with self._unit_of_work_factory() as uow:
            book = uow.books.get_by_id(book_id)

            if book is None:
                raise BookNotFoundError(f"Book with id '{book_id}' was not found.")

            book.update_details(title=title, author=author)
            uow.books.update(book)
            uow.commit()

            return book
