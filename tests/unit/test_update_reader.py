from unittest.mock import Mock, create_autospec
from uuid import uuid4

import pytest

from libracore.application.exceptions.reader_not_found_error import (
    ReaderNotFoundError,
)
from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.update_reader import UpdateReader
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


@pytest.fixture
def unit_of_work():
    uow = create_autospec(UnitOfWork, instance=True)
    uow.__enter__.return_value = uow
    uow.readers = create_autospec(ReaderRepository, instance=True)
    return uow


@pytest.fixture
def unit_of_work_factory(unit_of_work):
    return Mock(return_value=unit_of_work)


@pytest.fixture
def update_reader(unit_of_work_factory):
    return UpdateReader(unit_of_work_factory)


def test_updates_existing_reader(unit_of_work, update_reader):
    reader = Reader("John", "Doe", Email("john@example.com"))
    unit_of_work.readers.get_by_id.return_value = reader

    result = update_reader.execute(
        reader.id,
        "Jane",
        "Smith",
        "jane@example.com",
    )

    assert result is reader
    assert reader.first_name == "Jane"
    assert reader.last_name == "Smith"
    assert reader.email == Email("jane@example.com")
    unit_of_work.readers.update.assert_called_once_with(reader)
    unit_of_work.commit.assert_called_once()


def test_raises_error_when_reader_does_not_exist(
    unit_of_work,
    update_reader,
):
    reader_id = uuid4()
    unit_of_work.readers.get_by_id.return_value = None

    with pytest.raises(ReaderNotFoundError):
        update_reader.execute(
            reader_id,
            "Jane",
            "Smith",
            "jane@example.com",
        )

    unit_of_work.readers.update.assert_not_called()
    unit_of_work.commit.assert_not_called()


def test_rejects_invalid_email_without_updating_reader(
    unit_of_work,
    update_reader,
):
    reader = Reader("John", "Doe", Email("john@example.com"))
    unit_of_work.readers.get_by_id.return_value = reader

    with pytest.raises(ValueError):
        update_reader.execute(
            reader.id,
            "Jane",
            "Smith",
            "invalid-email",
        )

    assert reader.first_name == "John"
    assert reader.last_name == "Doe"
    assert reader.email == Email("john@example.com")
    unit_of_work.readers.update.assert_not_called()
    unit_of_work.commit.assert_not_called()
