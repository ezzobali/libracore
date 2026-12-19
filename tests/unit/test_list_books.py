from unittest.mock import Mock, create_autospec

import pytest

from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.list_books import ListBooks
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
def list_books(unit_of_work_factory):
    return ListBooks(unit_of_work_factory)


def test_returns_all_books(unit_of_work, list_books):
    books = [
        Book(title="Clean Code", author="Robert C. Martin"),
        Book(title="The Pragmatic Programmer", author="David Thomas"),
    ]
    unit_of_work.books.get_all.return_value = books

    result = list_books.execute()

    assert result == books
    assert len(result) == 2
    unit_of_work.books.get_all.assert_called_once_with()
    unit_of_work.commit.assert_not_called()


def test_returns_empty_list_when_no_books_exist(
    unit_of_work,
    list_books,
):
    unit_of_work.books.get_all.return_value = []

    result = list_books.execute()

    assert result == []
    unit_of_work.books.get_all.assert_called_once_with()
    unit_of_work.commit.assert_not_called()
