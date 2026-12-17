from unittest.mock import create_autospec
from uuid import uuid4

import pytest

from libracore.application.exceptions.book_not_found_error import (
    BookNotFoundError,
)
from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.use_cases.update_book import UpdateBook
from libracore.domain.entities.book import Book


@pytest.fixture
def book_repository():
    return create_autospec(BookRepository, instance=True)


@pytest.fixture
def update_book(book_repository):
    return UpdateBook(book_repository)


def test_updates_existing_book(book_repository, update_book):
    book = Book(title="Old Title", author="Old Author")
    book_repository.get_by_id.return_value = book

    result = update_book.execute(
        book_id=book.id,
        title="New Title",
        author="New Author",
    )

    assert result is book
    assert result.title == "New Title"
    assert result.author == "New Author"
    book_repository.get_by_id.assert_called_once_with(book.id)
    book_repository.update.assert_called_once_with(book)


def test_raises_error_when_book_does_not_exist(
    book_repository,
    update_book,
):
    book_id = uuid4()
    book_repository.get_by_id.return_value = None

    with pytest.raises(BookNotFoundError):
        update_book.execute(
            book_id=book_id,
            title="New Title",
            author="New Author",
        )

    book_repository.update.assert_not_called()


def test_rejects_empty_title_without_updating_book(
    book_repository,
    update_book,
):
    book = Book(title="Old Title", author="Old Author")
    book_repository.get_by_id.return_value = book

    with pytest.raises(ValueError):
        update_book.execute(
            book_id=book.id,
            title="   ",
            author="New Author",
        )

    book_repository.update.assert_not_called()
