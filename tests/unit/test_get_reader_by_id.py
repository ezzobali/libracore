from unittest.mock import create_autospec
from uuid import uuid4

import pytest

from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.use_cases.get_reader_by_id import GetReaderById
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


@pytest.fixture
def reader_repository():
    return create_autospec(ReaderRepository, instance=True)


@pytest.fixture
def get_reader_by_id(reader_repository):
    return GetReaderById(reader_repository)


def test_returns_reader_when_it_exists(
    reader_repository,
    get_reader_by_id,
):
    reader = Reader(
        first_name="John",
        last_name="Doe",
        email=Email("john@example.com"),
    )
    reader_repository.get_by_id.return_value = reader

    result = get_reader_by_id.execute(reader.id)

    assert result == reader
    reader_repository.get_by_id.assert_called_once_with(reader.id)


def test_returns_none_when_reader_does_not_exist(
    reader_repository,
    get_reader_by_id,
):
    reader_id = uuid4()
    reader_repository.get_by_id.return_value = None

    result = get_reader_by_id.execute(reader_id)

    assert result is None
    reader_repository.get_by_id.assert_called_once_with(reader_id)
