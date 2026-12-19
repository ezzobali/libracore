from unittest.mock import Mock, create_autospec
from uuid import uuid4

import pytest

from libracore.application.exceptions.book_not_found_error import (
    BookNotFoundError,
)
from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.restore_book import RestoreBook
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
def restore_book(unit_of_work_factory):
    return RestoreBook(unit_of_work_factory)


def test_restores_archived_book(unit_of_work, restore_book):
    book = Book(title="Clean Code", author="Robert C. Martin")
    book.archive()
    unit_of_work.books.get_by_id.return_value = book

    result = restore_book.execute(book.id)

    assert result is book
    assert result.is_archived is False
    unit_of_work.books.get_by_id.assert_called_once_with(book.id)
    unit_of_work.books.update.assert_called_once_with(book)
    unit_of_work.commit.assert_called_once()


def test_raises_error_when_book_does_not_exist(
    unit_of_work,
    restore_book,
):
    book_id = uuid4()
    unit_of_work.books.get_by_id.return_value = None

    with pytest.raises(BookNotFoundError):
        restore_book.execute(book_id)

    unit_of_work.books.update.assert_not_called()
    unit_of_work.commit.assert_not_called()
