from unittest.mock import create_autospec

import pytest

from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.use_cases.create_book import CreateBook
from libracore.domain.entities.book import Book
from libracore.domain.value_objects.isbn import ISBN


@pytest.fixture
def book_repository():
    return create_autospec(BookRepository, instance=True)


@pytest.fixture
def create_book(book_repository):
    return CreateBook(book_repository)


def test_create_book_without_isbn(create_book, book_repository):
    result = create_book.execute(
        title="Clean Code",
        author="Robert C. Martin",
    )

    assert isinstance(result, Book)
    assert result.title == "Clean Code"
    assert result.author == "Robert C. Martin"
    assert result.isbn is None
    book_repository.add.assert_called_once_with(result)


def test_create_book_with_isbn(create_book, book_repository):
    isbn = ISBN("9780132350884")

    result = create_book.execute(
        title="Clean Code",
        author="Robert C. Martin",
        isbn=isbn,
    )

    assert result.isbn == isbn
    book_repository.add.assert_called_once_with(result)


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
    book_repository,
    title,
    author,
):
    with pytest.raises(ValueError):
        create_book.execute(title=title, author=author)

    book_repository.add.assert_not_called()
