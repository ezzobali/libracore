from unittest.mock import create_autospec
from uuid import uuid4

import pytest

from libracore.application.exceptions.reader_not_found_error import (
    ReaderNotFoundError,
)
from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.use_cases.restore_reader import RestoreReader
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


@pytest.fixture
def reader_repository():
    return create_autospec(ReaderRepository, instance=True)


@pytest.fixture
def restore_reader(reader_repository):
    return RestoreReader(reader_repository)


def test_restores_archived_reader(reader_repository, restore_reader):
    reader_id = uuid4()
    reader = Reader("John", "Doe", Email("john@example.com"))
    reader.archive()
    reader_repository.get_by_id.return_value = reader

    result = restore_reader.execute(reader_id)

    assert result is reader
    assert reader.is_archived is False
    reader_repository.get_by_id.assert_called_once_with(reader_id)
    reader_repository.update.assert_called_once_with(reader)


def test_raises_error_when_reader_does_not_exist(
    reader_repository,
    restore_reader,
):
    reader_id = uuid4()
    reader_repository.get_by_id.return_value = None

    with pytest.raises(ReaderNotFoundError):
        restore_reader.execute(reader_id)

    reader_repository.update.assert_not_called()
