from unittest.mock import create_autospec
from uuid import uuid4

import pytest

from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.use_cases.get_book_by_id import GetBookById
from libracore.domain.entities.book import Book


@pytest.fixture
def book_repository():
    return create_autospec(BookRepository, instance=True)


@pytest.fixture
def get_book_by_id(book_repository):
    return GetBookById(book_repository)


def test_returns_book_when_it_exists(book_repository, get_book_by_id):
    book = Book(title="Clean Code", author="Robert C. Martin")
    book_repository.get_by_id.return_value = book

    result = get_book_by_id.execute(book.id)

    assert result == book
    book_repository.get_by_id.assert_called_once_with(book.id)


def test_returns_none_when_book_does_not_exist(
    book_repository,
    get_book_by_id,
):
    book_id = uuid4()
    book_repository.get_by_id.return_value = None

    result = get_book_by_id.execute(book_id)

    assert result is None
    book_repository.get_by_id.assert_called_once_with(book_id)
