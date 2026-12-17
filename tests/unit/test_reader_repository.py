from typing import get_type_hints

from libracore.application.interfaces.reader_repository import ReaderRepository


def test_reader_repository_is_a_protocol() -> None:
    assert getattr(ReaderRepository, "_is_protocol", False) is True


def test_reader_repository_defines_required_methods() -> None:
    expected_methods = {
        "add",
        "get_by_id",
        "get_all",
        "update",
        "delete",
        "get_by_email",
    }

    actual_methods = {
        name
        for name in expected_methods
        if callable(getattr(ReaderRepository, name, None))
    }

    assert actual_methods == expected_methods


def test_reader_repository_add_accepts_reader() -> None:
    hints = get_type_hints(ReaderRepository.add)

    assert hints["reader"].__name__ == "Reader"


def test_reader_repository_get_by_email_accepts_email() -> None:
    hints = get_type_hints(ReaderRepository.get_by_email)

    assert hints["email"].__name__ == "Email"
