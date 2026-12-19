from unittest.mock import Mock, create_autospec

import pytest

from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.create_book import CreateBook
from libracore.domain.entities.book import Book
from libracore.domain.value_objects.isbn import ISBN


@pytest.fixture
def unit_of_work():
    uow = create_autospec(UnitOfWork, instance=True)
    uow.__enter__.return_value = uow

    uow.books = create_autospec(BookRepository, instance=True)

    return uow


@pytest.fixture
def unit_of_work_factory(unit_of_work):
    return Mock(return_value=unit_of_work)


@pytest.fixture
def create_book(unit_of_work_factory):
    return CreateBook(unit_of_work_factory)


def test_create_book_without_isbn(create_book, unit_of_work):
    result = create_book.execute(
        title="Clean Code",
        author="Robert C. Martin",
    )

    assert isinstance(result, Book)
    assert result.title == "Clean Code"
    assert result.author == "Robert C. Martin"
    assert result.isbn is None

    unit_of_work.books.add.assert_called_once_with(result)
    unit_of_work.commit.assert_called_once()


def test_create_book_with_isbn(create_book, unit_of_work):
    isbn = ISBN("9780132350884")

    result = create_book.execute(
        title="Clean Code",
        author="Robert C. Martin",
        isbn=isbn,
    )

    assert result.isbn == isbn
    unit_of_work.books.add.assert_called_once_with(result)
    unit_of_work.commit.assert_called_once()


@pytest.mark.parametrize(
    ("title", "author"),
    [
        ("", "Robert C. Martin"),
        ("   ", "Robert C. Martin"),
        ("Clean Code", ""),
        ("Clean Code", "   "),
    ],
)
def test_create_book_rejects_empty_title_or_author(
    create_book,
    unit_of_work,
    title,
    author,
):
    with pytest.raises(ValueError):
        create_book.execute(title=title, author=author)

    unit_of_work.books.add.assert_not_called()
    unit_of_work.commit.assert_not_called()
