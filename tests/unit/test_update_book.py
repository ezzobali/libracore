from unittest.mock import Mock, create_autospec
from uuid import uuid4

import pytest

from libracore.application.exceptions.book_not_found_error import (
    BookNotFoundError,
)
from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.update_book import UpdateBook
from libracore.domain.entities.book import Book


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
def update_book(unit_of_work_factory):
    return UpdateBook(unit_of_work_factory)


def test_updates_existing_book(unit_of_work, update_book):
    book = Book(title="Old Title", author="Old Author")
    unit_of_work.books.get_by_id.return_value = book

    result = update_book.execute(
        book_id=book.id,
        title="New Title",
        author="New Author",
    )

    assert result is book
    assert result.title == "New Title"
    assert result.author == "New Author"
    unit_of_work.books.get_by_id.assert_called_once_with(book.id)
    unit_of_work.books.update.assert_called_once_with(book)
    unit_of_work.commit.assert_called_once()


def test_raises_error_when_book_does_not_exist(
    unit_of_work,
    update_book,
):
    book_id = uuid4()
    unit_of_work.books.get_by_id.return_value = None

    with pytest.raises(BookNotFoundError):
        update_book.execute(
            book_id=book_id,
            title="New Title",
            author="New Author",
        )

    unit_of_work.books.update.assert_not_called()
    unit_of_work.commit.assert_not_called()


@pytest.mark.parametrize(
    ("title", "author"),
    [
        ("   ", "New Author"),
        ("New Title", "   "),
    ],
)
def test_rejects_empty_title_or_author(
    unit_of_work,
    update_book,
    title,
    author,
):
    book = Book(title="Old Title", author="Old Author")
    unit_of_work.books.get_by_id.return_value = book

    with pytest.raises(ValueError):
        update_book.execute(
            book_id=book.id,
            title=title,
            author=author,
        )

    assert book.title == "Old Title"
    assert book.author == "Old Author"
    unit_of_work.books.update.assert_not_called()
    unit_of_work.commit.assert_not_called()
