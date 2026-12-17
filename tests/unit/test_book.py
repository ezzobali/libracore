from uuid import UUID, uuid4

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


def test_books_with_same_id_are_equal():
    book_id = uuid4()

    book1 = Book(
        title="Clean Code",
        author="Robert C. Martin",
        id=book_id,
    )
    book2 = Book(
        title="Different Title",
        author="Different Author",
        id=book_id,
    )

    assert book1 == book2


def test_books_with_different_ids_are_not_equal():
    book1 = Book("Clean Code", "Robert C. Martin")
    book2 = Book("Clean Code", "Robert C. Martin")

    assert book1 != book2


def test_books_with_same_id_have_same_hash():
    book_id = uuid4()

    book1 = Book("Clean Code", "Robert C. Martin", id=book_id)
    book2 = Book("Different Title", "Different Author", id=book_id)

    assert hash(book1) == hash(book2)


def test_book_is_not_equal_to_another_entity_type():
    book = Book("Clean Code", "Robert C. Martin")

    assert book != object()


def test_update_details_changes_book_information():
    book = Book("Clean Code", "Robert C. Martin")

    book.update_details(
        title="The Pragmatic Programmer",
        author="David Thomas",
    )

    assert book.title == "The Pragmatic Programmer"
    assert book.author == "David Thomas"


@pytest.mark.parametrize(
    ("title", "author"),
    [
        ("", "Robert C. Martin"),
        ("Clean Code", ""),
        ("   ", "Robert C. Martin"),
        ("Clean Code", "   "),
    ],
)
def test_update_details_rejects_empty_values(title, author):
    book = Book("Clean Code", "Robert C. Martin")

    with pytest.raises(ValueError):
        book.update_details(title=title, author=author)

    assert book.title == "Clean Code"
    assert book.author == "Robert C. Martin"
