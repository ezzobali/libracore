from collections.abc import Callable

from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.book import Book


class SearchBooks:
    """Use case responsible for searching books."""

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

    def execute(self, query: str) -> list[Book]:
        normalized_query = query.strip()

        if not normalized_query:
            raise ValueError("Search query cannot be empty.")

        with self._unit_of_work_factory() as uow:
            return uow.books.search(normalized_query)
