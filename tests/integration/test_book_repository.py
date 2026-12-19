from uuid import uuid4

from sqlalchemy import select

from libracore.domain.entities.book import Book
from libracore.domain.value_objects.isbn import ISBN
from libracore.infrastructure.persistence.book_repository import (
    BookRepositorySqlAlchemy,
)
from libracore.infrastructure.persistence.database import Database
from libracore.infrastructure.persistence.models import Base, BookModel


def test_add_persists_book_in_database() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    book = Book(
        title="Clean Architecture",
        author="Robert C. Martin",
    )

    with database.session_factory() as session:
        repository = BookRepositorySqlAlchemy(session)

        repository.add(book)
        session.commit()

        persisted_book = session.scalar(
            select(BookModel).where(BookModel.id == book.id)
        )

        assert persisted_book is not None
        assert persisted_book.title == "Clean Architecture"
        assert persisted_book.author == "Robert C. Martin"

    database.dispose()


def test_get_by_id_returns_existing_book() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    book = Book(
        title="Clean Architecture",
        author="Robert C. Martin",
    )

    with database.session_factory() as session:
        repository = BookRepositorySqlAlchemy(session)
        repository.add(book)
        session.commit()

        retrieved_book = repository.get_by_id(book.id)

        assert retrieved_book is not None
        assert retrieved_book.id == book.id
        assert retrieved_book.title == book.title
        assert retrieved_book.author == book.author

    database.dispose()


def test_get_by_id_returns_none_for_unknown_id() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        repository = BookRepositorySqlAlchemy(session)

        result = repository.get_by_id(uuid4())

        assert result is None

    database.dispose()


def test_get_all_returns_all_books() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    book_1 = Book(
        title="Clean Architecture",
        author="Robert C. Martin",
    )
    book_2 = Book(
        title="Domain-Driven Design",
        author="Eric Evans",
    )

    with database.session_factory() as session:
        repository = BookRepositorySqlAlchemy(session)

        repository.add(book_1)
        repository.add(book_2)
        session.commit()

        books = repository.get_all()

        assert len(books) == 2
        assert {book.id for book in books} == {
            book_1.id,
            book_2.id,
        }

    database.dispose()


def test_update_persists_book_changes() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    book = Book(
        title="Clean Architecture",
        author="Robert C. Martin",
    )

    with database.session_factory() as session:
        repository = BookRepositorySqlAlchemy(session)

        repository.add(book)
        session.commit()

        book.update_details(
            title="Clean Architecture, Second Edition",
            author="Robert C. Martin",
        )

        repository.update(book)
        session.commit()

        updated_book = session.get(BookModel, book.id)

        assert updated_book is not None
        assert updated_book.title == "Clean Architecture, Second Edition"

    database.dispose()


def test_search_finds_books_by_title() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        repository = BookRepositorySqlAlchemy(session)
        repository.add(Book(title="Clean Architecture", author="Robert C. Martin"))
        repository.add(Book(title="Domain-Driven Design", author="Eric Evans"))
        session.commit()

        results = repository.search("Clean")

        assert len(results) == 1
        assert results[0].title == "Clean Architecture"

    database.dispose()


def test_search_is_case_insensitive() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        repository = BookRepositorySqlAlchemy(session)
        repository.add(Book(title="Clean Architecture", author="Robert C. Martin"))
        session.commit()

        results = repository.search("clean")

        assert len(results) == 1

    database.dispose()


def test_search_finds_books_by_author() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        repository = BookRepositorySqlAlchemy(session)
        repository.add(Book(title="Clean Architecture", author="Robert C. Martin"))
        session.commit()

        results = repository.search("Martin")

        assert len(results) == 1

    database.dispose()


def test_isbn_is_persisted_and_reconstructed_correctly() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    isbn = ISBN("978-3-030-93841-3")
    book = Book(
        title="Artificial Intelligence and Machine Learning",
        author="Luis A. Leiva",
        isbn=isbn,
    )

    with database.session_factory() as session:
        repository = BookRepositorySqlAlchemy(session)

        # Persist the book.
        repository.add(book)
        session.commit()

        # Verify the raw ISBN value stored in SQLite.
        persisted_book = session.get(BookModel, book.id)

        assert persisted_book is not None
        assert persisted_book.isbn == "9783030938413"

        # Verify reconstruction through get_by_id().
        retrieved_book = repository.get_by_id(book.id)

        assert retrieved_book is not None
        assert retrieved_book.isbn == isbn
        assert retrieved_book.isbn.value == "9783030938413"

        # Verify reconstruction through get_all().
        books = repository.get_all()

        assert len(books) == 1
        assert books[0].isbn == isbn

    database.dispose()
