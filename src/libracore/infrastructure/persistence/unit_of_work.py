from types import TracebackType

from sqlalchemy.orm import Session, sessionmaker

from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.infrastructure.persistence.book_repository import (
    BookRepositorySqlAlchemy,
)
from libracore.infrastructure.persistence.loan_repository import (
    LoanRepositorySqlAlchemy,
)
from libracore.infrastructure.persistence.reader_repository import (
    ReaderRepositorySqlAlchemy,
)


class SqlAlchemyUnitOfWork(UnitOfWork):
    """Manage repositories and transactions through a shared SQLAlchemy session."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self.session_factory = session_factory
        self.session: Session
        self.books: BookRepositorySqlAlchemy
        self.readers: ReaderRepositorySqlAlchemy
        self.loans: LoanRepositorySqlAlchemy

    def __enter__(self) -> "SqlAlchemyUnitOfWork":
        self.session = self.session_factory()

        self.books = BookRepositorySqlAlchemy(self.session)
        self.readers = ReaderRepositorySqlAlchemy(self.session)
        self.loans = LoanRepositorySqlAlchemy(self.session)

        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        try:
            if exc_type is not None:
                self.rollback()
        finally:
            self.session.close()

    def commit(self) -> None:
        """Commit the current transaction."""
        self.session.commit()

    def rollback(self) -> None:
        """Roll back the current transaction."""
        self.session.rollback()
