from unittest.mock import Mock, create_autospec
from uuid import uuid4

import pytest

from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.get_book_by_id import GetBookById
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
def get_book_by_id(unit_of_work_factory):
    return GetBookById(unit_of_work_factory)


def test_returns_book_when_it_exists(unit_of_work, get_book_by_id):
    book = Book(title="Clean Code", author="Robert C. Martin")
    unit_of_work.books.get_by_id.return_value = book

    result = get_book_by_id.execute(book.id)

    assert result == book
    unit_of_work.books.get_by_id.assert_called_once_with(book.id)
    unit_of_work.commit.assert_not_called()


def test_returns_none_when_book_does_not_exist(
    unit_of_work,
    get_book_by_id,
):
    book_id = uuid4()
    unit_of_work.books.get_by_id.return_value = None

    result = get_book_by_id.execute(book_id)

    assert result is None
    unit_of_work.books.get_by_id.assert_called_once_with(book_id)
    unit_of_work.commit.assert_not_called()
