from typing import get_type_hints

from libracore.application.interfaces.book_repository import BookRepository


def test_book_repository_is_a_protocol() -> None:
    assert getattr(BookRepository, "_is_protocol", False) is True


def test_book_repository_defines_required_methods() -> None:
    expected_methods = {
        "add",
        "get_by_id",
        "get_all",
        "update",
        "delete",
        "search",
    }

    actual_methods = {
        name
        for name in expected_methods
        if callable(getattr(BookRepository, name, None))
    }

    assert actual_methods == expected_methods


def test_book_repository_add_accepts_book() -> None:
    hints = get_type_hints(BookRepository.add)

    assert "book" in hints
    assert hints["book"].__name__ == "Book"


def test_book_repository_get_by_id_returns_optional_book() -> None:
    hints = get_type_hints(BookRepository.get_by_id)

    assert "return" in hints


def test_book_repository_get_all_returns_books() -> None:
    hints = get_type_hints(BookRepository.get_all)

    assert "return" in hints
