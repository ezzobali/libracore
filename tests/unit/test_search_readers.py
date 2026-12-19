from unittest.mock import Mock, create_autospec

import pytest

from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.search_readers import SearchReaders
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
def search_readers(unit_of_work_factory):
    return SearchReaders(unit_of_work_factory)


def test_returns_reader_when_email_exists(unit_of_work, search_readers):
    email = Email("john@example.com")
    reader = Reader("John", "Doe", email)
    unit_of_work.readers.get_by_email.return_value = reader

    result = search_readers.execute(email)

    assert result == reader
    unit_of_work.readers.get_by_email.assert_called_once_with(email)
    unit_of_work.commit.assert_not_called()


def test_returns_none_when_email_does_not_exist(
    unit_of_work,
    search_readers,
):
    email = Email("unknown@example.com")
    unit_of_work.readers.get_by_email.return_value = None

    result = search_readers.execute(email)

    assert result is None
    unit_of_work.readers.get_by_email.assert_called_once_with(email)
    unit_of_work.commit.assert_not_called()
