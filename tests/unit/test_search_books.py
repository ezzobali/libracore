from unittest.mock import create_autospec

import pytest

from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.use_cases.search_books import SearchBooks
from libracore.domain.entities.book import Book


@pytest.fixture
def book_repository():
    return create_autospec(BookRepository, instance=True)


@pytest.fixture
def search_books(book_repository):
    return SearchBooks(book_repository)


def test_returns_matching_books(book_repository, search_books):
    books = [
        Book(title="Clean Code", author="Robert C. Martin"),
        Book(title="Clean Architecture", author="Robert C. Martin"),
    ]
    book_repository.search.return_value = books

    result = search_books.execute("Clean")

    assert result == books
    book_repository.search.assert_called_once_with("Clean")


def test_returns_empty_list_when_no_match_exists(
    book_repository,
    search_books,
):
    book_repository.search.return_value = []

    result = search_books.execute("Unknown")

    assert result == []
    book_repository.search.assert_called_once_with("Unknown")


def test_rejects_empty_search_query(book_repository, search_books):
    with pytest.raises(ValueError):
        search_books.execute("   ")

    book_repository.search.assert_not_called()
