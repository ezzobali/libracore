from unittest.mock import Mock, create_autospec
from uuid import uuid4

import pytest

from libracore.application.exceptions.reader_not_found_error import (
    ReaderNotFoundError,
)
from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.restore_reader import RestoreReader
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
def restore_reader(unit_of_work_factory):
    return RestoreReader(unit_of_work_factory)


def test_restores_archived_reader(unit_of_work, restore_reader):
    reader_id = uuid4()
    reader = Reader("John", "Doe", Email("john@example.com"))
    reader.archive()
    unit_of_work.readers.get_by_id.return_value = reader

    result = restore_reader.execute(reader_id)

    assert result is reader
    assert reader.is_archived is False
    unit_of_work.readers.get_by_id.assert_called_once_with(reader_id)
    unit_of_work.readers.update.assert_called_once_with(reader)
    unit_of_work.commit.assert_called_once()


def test_raises_error_when_reader_does_not_exist(
    unit_of_work,
    restore_reader,
):
    reader_id = uuid4()
    unit_of_work.readers.get_by_id.return_value = None

    with pytest.raises(ReaderNotFoundError):
        restore_reader.execute(reader_id)

    unit_of_work.readers.update.assert_not_called()
    unit_of_work.commit.assert_not_called()
