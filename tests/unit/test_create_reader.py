from unittest.mock import Mock, create_autospec

import pytest

from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.create_reader import CreateReader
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
def create_reader(unit_of_work_factory):
    return CreateReader(unit_of_work_factory)


def test_creates_reader(unit_of_work, create_reader):
    result = create_reader.execute(
        first_name="John",
        last_name="Doe",
        email="JOHN.DOE@example.com",
    )

    assert isinstance(result, Reader)
    assert result.first_name == "John"
    assert result.last_name == "Doe"
    assert result.email == Email("john.doe@example.com")
    unit_of_work.readers.add.assert_called_once_with(result)
    unit_of_work.commit.assert_called_once()


def test_rejects_invalid_email(unit_of_work, create_reader):
    with pytest.raises(ValueError):
        create_reader.execute(
            first_name="John",
            last_name="Doe",
            email="invalid-email",
        )

    unit_of_work.readers.add.assert_not_called()
    unit_of_work.commit.assert_not_called()


def test_rejects_empty_first_name(unit_of_work, create_reader):
    with pytest.raises(ValueError):
        create_reader.execute(
            first_name=" ",
            last_name="Doe",
            email="john@example.com",
        )

    unit_of_work.readers.add.assert_not_called()
    unit_of_work.commit.assert_not_called()
