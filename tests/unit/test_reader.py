from uuid import UUID

import pytest

from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


def test_reader_is_created_with_default_values() -> None:
    email = Email("reader@example.com")

    reader = Reader(
        first_name="Alice",
        last_name="Martin",
        email=email,
    )

    assert isinstance(reader.id, UUID)
    assert reader.first_name == "Alice"
    assert reader.last_name == "Martin"
    assert reader.email == email
    assert reader.is_archived is False


def test_reader_generates_unique_ids() -> None:
    first_reader = Reader(
        first_name="Alice",
        last_name="Martin",
        email=Email("alice@example.com"),
    )

    second_reader = Reader(
        first_name="Bob",
        last_name="Durand",
        email=Email("bob@example.com"),
    )

    assert first_reader.id != second_reader.id


@pytest.mark.parametrize(
    ("first_name", "last_name"),
    [
        ("", "Martin"),
        ("   ", "Martin"),
        ("Alice", ""),
        ("Alice", "   "),
    ],
)
def test_reader_rejects_empty_names(
    first_name: str,
    last_name: str,
) -> None:
    with pytest.raises(ValueError):
        Reader(
            first_name=first_name,
            last_name=last_name,
            email=Email("reader@example.com"),
        )


def test_reader_normalizes_names() -> None:
    reader = Reader(
        first_name="  Alice  ",
        last_name="  Martin  ",
        email=Email("alice@example.com"),
    )

    assert reader.first_name == "Alice"
    assert reader.last_name == "Martin"


def test_reader_can_be_archived() -> None:
    reader = Reader(
        first_name="Alice",
        last_name="Martin",
        email=Email("alice@example.com"),
    )

    reader.archive()

    assert reader.is_archived is True


def test_reader_can_be_restored() -> None:
    reader = Reader(
        first_name="Alice",
        last_name="Martin",
        email=Email("alice@example.com"),
    )

    reader.archive()
    reader.restore()

    assert reader.is_archived is False


def test_update_details_changes_reader_information():
    reader = Reader(
        first_name="John",
        last_name="Doe",
        email=Email("john@example.com"),
    )

    reader.update_details(
        first_name="Jane",
        last_name="Smith",
        email=Email("jane@example.com"),
    )

    assert reader.first_name == "Jane"
    assert reader.last_name == "Smith"
    assert reader.email == Email("jane@example.com")


@pytest.mark.parametrize(
    ("first_name", "last_name"),
    [
        ("", "Doe"),
        ("John", ""),
        ("   ", "Doe"),
        ("John", "   "),
    ],
)
def test_update_details_rejects_empty_names(first_name, last_name):
    reader = Reader("John", "Doe", Email("john@example.com"))

    with pytest.raises(ValueError):
        reader.update_details(
            first_name=first_name,
            last_name=last_name,
            email=Email("jane@example.com"),
        )


def test_update_details_rejects_invalid_email_type():
    reader = Reader("John", "Doe", Email("john@example.com"))

    with pytest.raises(TypeError):
        reader.update_details(
            first_name="Jane",
            last_name="Smith",
            email="jane@example.com",
        )
