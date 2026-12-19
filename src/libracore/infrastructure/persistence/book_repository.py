from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from libracore.application.interfaces.book_repository import BookRepository
from libracore.domain.entities.book import Book
from libracore.domain.value_objects.isbn import ISBN
from libracore.infrastructure.persistence.models import BookModel


class BookRepositorySqlAlchemy(BookRepository):
    """SQLAlchemy implementation of the book repository."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, book: Book) -> None:
        model = BookModel(
            id=book.id,
            title=book.title,
            author=book.author,
            isbn=book.isbn.value if book.isbn else None,
            is_archived=book.is_archived,
        )
        self.session.add(model)

    def get_by_id(self, book_id: UUID) -> Book | None:
        model = self.session.get(BookModel, book_id)

        if model is None:
            return None

        return Book(
            id=model.id,
            title=model.title,
            author=model.author,
            isbn=ISBN(model.isbn) if model.isbn is not None else None,
            is_archived=model.is_archived,
        )

    def get_all(self) -> list[Book]:
        statement = select(BookModel)
        models = self.session.scalars(statement).all()

        return [
            Book(
                id=model.id,
                title=model.title,
                author=model.author,
                isbn=ISBN(model.isbn) if model.isbn is not None else None,
                is_archived=model.is_archived,
            )
            for model in models
        ]

    def update(self, book: Book) -> None:
        model = self.session.get(BookModel, book.id)

        if model is None:
            raise LookupError(f"Book with id {book.id} not found")

        model.title = book.title
        model.author = book.author
        model.isbn = book.isbn.value if book.isbn is not None else None
        model.is_archived = book.is_archived

    def search(self, query: str) -> list[Book]:
        statement = select(BookModel).where(
            BookModel.title.ilike(f"%{query}%") | BookModel.author.ilike(f"%{query}%")
        )

        models = self.session.scalars(statement).all()

        return [
            Book(
                id=model.id,
                title=model.title,
                author=model.author,
                isbn=ISBN(model.isbn) if model.isbn is not None else None,
                is_archived=model.is_archived,
            )
            for model in models
        ]
