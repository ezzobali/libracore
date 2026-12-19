from unittest.mock import Mock, create_autospec
from uuid import uuid4

import pytest

from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.get_reader_by_id import GetReaderById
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
def get_reader_by_id(unit_of_work_factory):
    return GetReaderById(unit_of_work_factory)


def test_returns_reader_when_it_exists(unit_of_work, get_reader_by_id):
    reader = Reader(
        first_name="John",
        last_name="Doe",
        email=Email("john@example.com"),
    )
    unit_of_work.readers.get_by_id.return_value = reader

    result = get_reader_by_id.execute(reader.id)

    assert result == reader
    unit_of_work.readers.get_by_id.assert_called_once_with(reader.id)
    unit_of_work.commit.assert_not_called()


def test_returns_none_when_reader_does_not_exist(
    unit_of_work,
    get_reader_by_id,
):
    reader_id = uuid4()
    unit_of_work.readers.get_by_id.return_value = None

    result = get_reader_by_id.execute(reader_id)

    assert result is None
    unit_of_work.readers.get_by_id.assert_called_once_with(reader_id)
    unit_of_work.commit.assert_not_called()
