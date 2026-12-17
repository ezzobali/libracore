from unittest.mock import create_autospec
from uuid import uuid4

import pytest

from libracore.application.exceptions.reader_not_found_error import (
    ReaderNotFoundError,
)
from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.use_cases.archive_reader import ArchiveReader
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


@pytest.fixture
def reader_repository():
    return create_autospec(ReaderRepository, instance=True)


@pytest.fixture
def archive_reader(reader_repository):
    return ArchiveReader(reader_repository)


def test_archives_existing_reader(reader_repository, archive_reader):
    reader_id = uuid4()
    reader = Reader("John", "Doe", Email("john@example.com"))
    reader_repository.get_by_id.return_value = reader

    result = archive_reader.execute(reader_id)

    assert result is reader
    assert reader.is_archived is True
    reader_repository.get_by_id.assert_called_once_with(reader_id)
    reader_repository.update.assert_called_once_with(reader)


def test_raises_error_when_reader_does_not_exist(
    reader_repository,
    archive_reader,
):
    reader_id = uuid4()
    reader_repository.get_by_id.return_value = None

    with pytest.raises(ReaderNotFoundError):
        archive_reader.execute(reader_id)

    reader_repository.update.assert_not_called()
