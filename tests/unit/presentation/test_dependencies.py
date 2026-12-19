from unittest.mock import MagicMock

from libracore.application.use_cases.archive_book import ArchiveBook
from libracore.application.use_cases.create_book import CreateBook
from libracore.application.use_cases.list_books import ListBooks
from libracore.application.use_cases.restore_book import RestoreBook
from libracore.application.use_cases.search_books import SearchBooks
from libracore.application.use_cases.update_book import UpdateBook
from libracore.presentation.streamlit.dependencies import (
    BookUseCases,
    create_book_use_cases,
)


def test_create_book_use_cases_returns_book_use_cases() -> None:
    container = MagicMock()
    container.unit_of_work_factory = MagicMock()

    result = create_book_use_cases(container)

    assert isinstance(result, BookUseCases)


def test_create_book_use_cases_creates_all_use_cases() -> None:
    container = MagicMock()
    container.unit_of_work_factory = MagicMock()

    result = create_book_use_cases(container)

    assert isinstance(result.list_books, ListBooks)
    assert isinstance(result.search_books, SearchBooks)
    assert isinstance(result.create_book, CreateBook)
    assert isinstance(result.update_book, UpdateBook)
    assert isinstance(result.archive_book, ArchiveBook)
    assert isinstance(result.restore_book, RestoreBook)


def test_all_use_cases_share_the_same_unit_of_work_factory() -> None:
    container = MagicMock()
    unit_of_work_factory = MagicMock()
    container.unit_of_work_factory = unit_of_work_factory

    result = create_book_use_cases(container)

    use_cases = (
        result.list_books,
        result.search_books,
        result.create_book,
        result.update_book,
        result.archive_book,
        result.restore_book,
    )

    for use_case in use_cases:
        assert use_case._unit_of_work_factory is unit_of_work_factory
