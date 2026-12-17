from unittest.mock import create_autospec
from uuid import uuid4

import pytest

from libracore.application.exceptions.book_not_found_error import (
    BookNotFoundError,
)
from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.use_cases.archive_book import ArchiveBook
from libracore.domain.entities.book import Book


@pytest.fixture
def book_repository():
    return create_autospec(BookRepository, instance=True)


@pytest.fixture
def archive_book(book_repository):
    return ArchiveBook(book_repository)


def test_archives_existing_book(book_repository, archive_book):
    book = Book(title="Clean Code", author="Robert C. Martin")
    book_repository.get_by_id.return_value = book

    result = archive_book.execute(book.id)

    assert result is book
    assert result.is_archived is True
    book_repository.get_by_id.assert_called_once_with(book.id)
    book_repository.update.assert_called_once_with(book)


def test_raises_error_when_book_does_not_exist(
    book_repository,
    archive_book,
):
    book_id = uuid4()
    book_repository.get_by_id.return_value = None

    with pytest.raises(BookNotFoundError):
        archive_book.execute(book_id)

    book_repository.update.assert_not_called()
