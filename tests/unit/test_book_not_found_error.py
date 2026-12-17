from libracore.application.exceptions.book_not_found_error import (
    BookNotFoundError,
)


def test_book_not_found_error_is_an_exception() -> None:
    assert issubclass(BookNotFoundError, Exception)


def test_book_not_found_error_preserves_message() -> None:
    error = BookNotFoundError("Book not found.")

    assert str(error) == "Book not found."
