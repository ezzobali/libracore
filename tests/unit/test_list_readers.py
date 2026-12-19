from unittest.mock import Mock, create_autospec

import pytest

from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.list_readers import ListReaders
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
def list_readers(unit_of_work_factory):
    return ListReaders(unit_of_work_factory)


def test_returns_all_readers(unit_of_work, list_readers):
    readers = [
        Reader("John", "Doe", Email("john@example.com")),
        Reader("Jane", "Smith", Email("jane@example.com")),
    ]
    unit_of_work.readers.get_all.return_value = readers

    result = list_readers.execute()

    assert result == readers
    assert len(result) == 2
    unit_of_work.readers.get_all.assert_called_once_with()
    unit_of_work.commit.assert_not_called()


def test_returns_empty_list_when_no_readers_exist(
    unit_of_work,
    list_readers,
):
    unit_of_work.readers.get_all.return_value = []

    result = list_readers.execute()

    assert result == []
    unit_of_work.readers.get_all.assert_called_once_with()
    unit_of_work.commit.assert_not_called()
