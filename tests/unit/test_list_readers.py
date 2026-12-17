from unittest.mock import create_autospec

import pytest

from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.use_cases.list_readers import ListReaders
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


@pytest.fixture
def reader_repository():
    return create_autospec(ReaderRepository, instance=True)


@pytest.fixture
def list_readers(reader_repository):
    return ListReaders(reader_repository)


def test_returns_all_readers(reader_repository, list_readers):
    readers = [
        Reader("John", "Doe", Email("john@example.com")),
        Reader("Jane", "Smith", Email("jane@example.com")),
    ]
    reader_repository.get_all.return_value = readers

    result = list_readers.execute()

    assert result == readers
    assert len(result) == 2
    reader_repository.get_all.assert_called_once_with()


def test_returns_empty_list_when_no_readers_exist(
    reader_repository,
    list_readers,
):
    reader_repository.get_all.return_value = []

    result = list_readers.execute()

    assert result == []
    reader_repository.get_all.assert_called_once_with()
