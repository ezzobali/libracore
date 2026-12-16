from uuid import UUID

import pytest

from libracore.domain.entities.book import Book
from libracore.domain.value_objects.isbn import ISBN


def test_book_is_created_with_default_values() -> None:
    book = Book(title="Clean Code", author="Robert C. Martin")

    assert isinstance(book.id, UUID)
    assert book.title == "Clean Code"
    assert book.author == "Robert C. Martin"
    assert book.isbn is None
    assert book.is_archived is False


def test_book_generates_unique_ids() -> None:
    first_book = Book(title="Book One", author="Author One")
    second_book = Book(title="Book Two", author="Author Two")

    assert first_book.id != second_book.id


def test_book_accepts_isbn() -> None:
    isbn = ISBN("9780306406157")

    book = Book(
        title="A Book",
        author="An Author",
        isbn=isbn,
    )

    assert book.isbn == isbn


@pytest.mark.parametrize(
    ("title", "author"),
    [
        ("", "Author"),
        ("   ", "Author"),
        ("Title", ""),
        ("Title", "   "),
    ],
)
def test_book_rejects_empty_title_or_author(
    title: str,
    author: str,
) -> None:
    with pytest.raises(ValueError):
        Book(title=title, author=author)


def test_book_normalizes_title_and_author() -> None:
    book = Book(
        title="  Clean Code  ",
        author="  Robert C. Martin  ",
    )

    assert book.title == "Clean Code"
    assert book.author == "Robert C. Martin"


def test_book_can_be_archived() -> None:
    book = Book(title="Clean Code", author="Robert C. Martin")

    book.archive()

    assert book.is_archived is True


def test_book_can_be_restored() -> None:
    book = Book(title="Clean Code", author="Robert C. Martin")
    book.archive()

    book.restore()

    assert book.is_archived is False
