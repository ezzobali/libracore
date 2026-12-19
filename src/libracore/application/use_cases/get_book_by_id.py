from collections.abc import Callable
from uuid import UUID

from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.book import Book


class GetBookById:
    """Use case responsible for retrieving a book by its identifier."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

    def execute(self, book_id: UUID) -> Book | None:
        with self._unit_of_work_factory() as uow:
            return uow.books.get_by_id(book_id)
