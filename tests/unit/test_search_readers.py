from unittest.mock import create_autospec

import pytest

from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.use_cases.search_readers import SearchReaders
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


@pytest.fixture
def reader_repository():
    return create_autospec(ReaderRepository, instance=True)


@pytest.fixture
def search_readers(reader_repository):
    return SearchReaders(reader_repository)


def test_returns_reader_when_email_exists(
    reader_repository,
    search_readers,
):
    email = Email("john@example.com")
    reader = Reader("John", "Doe", email)
    reader_repository.get_by_email.return_value = reader

    result = search_readers.execute(email)

    assert result == reader
    reader_repository.get_by_email.assert_called_once_with(email)


def test_returns_none_when_email_does_not_exist(
    reader_repository,
    search_readers,
):
    email = Email("unknown@example.com")
    reader_repository.get_by_email.return_value = None

    result = search_readers.execute(email)

    assert result is None
    reader_repository.get_by_email.assert_called_once_with(email)
