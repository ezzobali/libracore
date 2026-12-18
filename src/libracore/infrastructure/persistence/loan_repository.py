from datetime import date
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.domain.entities.book import Book
from libracore.domain.entities.loan import Loan
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email
from libracore.domain.value_objects.isbn import ISBN
from libracore.domain.value_objects.loan_period import LoanPeriod
from libracore.infrastructure.persistence.models import (
    BookModel,
    LoanModel,
    ReaderModel,
)


class LoanRepositorySqlAlchemy(LoanRepository):
    """SQLAlchemy implementation of the loan repository."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, loan: Loan) -> None:
        model = LoanModel(
            id=loan.id,
            book_id=loan.book.id,
            reader_id=loan.reader.id,
            start_date=loan.period.start_date,
            due_date=loan.period.due_date,
            returned_at=loan.returned_at,
        )
        self.session.add(model)

    def get_by_id(self, loan_id: UUID) -> Loan | None:
        model = self.session.get(LoanModel, loan_id)

        if model is None:
            return None

        return self._to_domain(model)

    def get_all(self) -> list[Loan]:
        statement = select(LoanModel)
        models = self.session.scalars(statement).all()

        return [self._to_domain(model) for model in models]

    def _to_domain(self, model: LoanModel) -> Loan:
        book_model = self.session.get(BookModel, model.book_id)
        reader_model = self.session.get(ReaderModel, model.reader_id)

        if book_model is None or reader_model is None:
            raise LookupError("Loan references a missing book or reader.")

        book = Book(
            title=book_model.title,
            author=book_model.author,
            isbn=ISBN(book_model.isbn) if book_model.isbn else None,
            id=book_model.id,
            is_archived=book_model.is_archived,
        )

        reader = Reader(
            first_name=reader_model.first_name,
            last_name=reader_model.last_name,
            email=Email(reader_model.email),
            id=reader_model.id,
            is_archived=reader_model.is_archived,
        )

        loan = Loan(
            book=book,
            reader=reader,
            period=LoanPeriod(
                start_date=model.start_date,
                due_date=model.due_date,
            ),
            id=model.id,
        )

        if model.returned_at is not None:
            loan.return_book(model.returned_at)

        return loan

    def get_active_by_book_id(self, book_id: UUID) -> Loan | None:
        statement = select(LoanModel).where(
            LoanModel.book_id == book_id,
            LoanModel.returned_at.is_(None),
        )
        model = self.session.scalar(statement)

        if model is None:
            return None

        return self._to_domain(model)

    def get_active_by_reader_id(self, reader_id: UUID) -> list[Loan]:
        statement = select(LoanModel).where(
            LoanModel.reader_id == reader_id,
            LoanModel.returned_at.is_(None),
        )
        models = self.session.scalars(statement).all()

        return [self._to_domain(model) for model in models]

    def get_overdue(self, today: date) -> list[Loan]:
        statement = select(LoanModel).where(
            LoanModel.returned_at.is_(None),
            LoanModel.due_date < today,
        )
        models = self.session.scalars(statement).all()

        return [self._to_domain(model) for model in models]

    def get_history_by_reader_id(self, reader_id: UUID) -> list[Loan]:
        statement = select(LoanModel).where(
            LoanModel.reader_id == reader_id,
        )
        models = self.session.scalars(statement).all()

        return [self._to_domain(model) for model in models]

    def get_history_by_book_id(self, book_id: UUID) -> list[Loan]:
        statement = select(LoanModel).where(
            LoanModel.book_id == book_id,
        )
        models = self.session.scalars(statement).all()

        return [self._to_domain(model) for model in models]

    def update(self, loan: Loan) -> None:
        model = self.session.get(LoanModel, loan.id)

        if model is None:
            raise LookupError(f"Loan with ID {loan.id} not found.")

        model.returned_at = loan.returned_at
