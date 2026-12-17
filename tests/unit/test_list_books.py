from unittest.mock import create_autospec

import pytest

from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.use_cases.list_books import ListBooks
from libracore.domain.entities.book import Book


@pytest.fixture
def book_repository():
    return create_autospec(BookRepository, instance=True)


@pytest.fixture
def list_books(book_repository):
    return ListBooks(book_repository)


def test_returns_all_books(book_repository, list_books):
    books = [
        Book(title="Clean Code", author="Robert C. Martin"),
        Book(title="The Pragmatic Programmer", author="David Thomas"),
    ]
    book_repository.get_all.return_value = books

    result = list_books.execute()

    assert result == books
    assert len(result) == 2
    book_repository.get_all.assert_called_once_with()


def test_returns_empty_list_when_no_books_exist(
    book_repository,
    list_books,
):
    book_repository.get_all.return_value = []

    result = list_books.execute()

    assert result == []
    book_repository.get_all.assert_called_once_with()
