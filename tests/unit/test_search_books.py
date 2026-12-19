from unittest.mock import Mock, create_autospec

import pytest

from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.search_books import SearchBooks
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
def search_books(unit_of_work_factory):
    return SearchBooks(unit_of_work_factory)


def test_returns_matching_books(unit_of_work, search_books):
    books = [
        Book(title="Clean Code", author="Robert C. Martin"),
        Book(title="Clean Architecture", author="Robert C. Martin"),
    ]
    unit_of_work.books.search.return_value = books

    result = search_books.execute("Clean")

    assert result == books
    unit_of_work.books.search.assert_called_once_with("Clean")
    unit_of_work.commit.assert_not_called()


def test_returns_empty_list_when_no_match_exists(
    unit_of_work,
    search_books,
):
    unit_of_work.books.search.return_value = []

    result = search_books.execute("Unknown")

    assert result == []
    unit_of_work.books.search.assert_called_once_with("Unknown")
    unit_of_work.commit.assert_not_called()


def test_normalizes_search_query(unit_of_work, search_books):
    unit_of_work.books.search.return_value = []

    search_books.execute("  Clean  ")

    unit_of_work.books.search.assert_called_once_with("Clean")


def test_rejects_empty_search_query(unit_of_work, search_books):
    with pytest.raises(ValueError, match="Search query cannot be empty"):
        search_books.execute("   ")

    unit_of_work.books.search.assert_not_called()
    unit_of_work.commit.assert_not_called()
