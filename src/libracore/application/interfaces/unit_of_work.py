from types import TracebackType
from typing import Protocol, Self

from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.application.interfaces.reader_repository import ReaderRepository


class UnitOfWork(Protocol):
    """Contract for managing application transactions."""

    books: BookRepository
    readers: ReaderRepository
    loans: LoanRepository

    def __enter__(self) -> Self:
        """Enter the unit of work context."""
        ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Exit the unit of work context."""
        ...

    def commit(self) -> None:
        """Commit the current transaction."""
        ...

    def rollback(self) -> None:
        """Roll back the current transaction."""
        ...
