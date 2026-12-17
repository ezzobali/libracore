from unittest.mock import create_autospec
from uuid import uuid4

import pytest

from libracore.application.exceptions.reader_not_found_error import (
    ReaderNotFoundError,
)
from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.use_cases.update_reader import UpdateReader
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


@pytest.fixture
def reader_repository():
    return create_autospec(ReaderRepository, instance=True)


@pytest.fixture
def update_reader(reader_repository):
    return UpdateReader(reader_repository)


def test_updates_existing_reader(reader_repository, update_reader):
    reader_id = uuid4()
    reader = Reader("John", "Doe", Email("john@example.com"))
    reader_repository.get_by_id.return_value = reader

    result = update_reader.execute(
        reader_id,
        "Jane",
        "Smith",
        "jane@example.com",
    )

    assert result is reader
    assert reader.first_name == "Jane"
    assert reader.last_name == "Smith"
    assert reader.email == Email("jane@example.com")
    reader_repository.update.assert_called_once_with(reader)


def test_raises_error_when_reader_does_not_exist(
    reader_repository,
    update_reader,
):
    reader_id = uuid4()
    reader_repository.get_by_id.return_value = None

    with pytest.raises(ReaderNotFoundError):
        update_reader.execute(
            reader_id,
            "Jane",
            "Smith",
            "jane@example.com",
        )

    reader_repository.update.assert_not_called()
