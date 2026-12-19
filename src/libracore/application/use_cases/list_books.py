from collections.abc import Callable

from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.book import Book


class ListBooks:
    """Use case responsible for retrieving all books."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

    def execute(self) -> list[Book]:
        with self._unit_of_work_factory() as uow:
            return uow.books.get_all()
