from unittest.mock import create_autospec

import pytest

from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.use_cases.create_reader import CreateReader
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


@pytest.fixture
def reader_repository():
    return create_autospec(ReaderRepository, instance=True)


@pytest.fixture
def create_reader(reader_repository):
    return CreateReader(reader_repository)


def test_creates_reader(reader_repository, create_reader):
    result = create_reader.execute(
        first_name="John",
        last_name="Doe",
        email="JOHN.DOE@example.com",
    )

    assert isinstance(result, Reader)
    assert result.first_name == "John"
    assert result.last_name == "Doe"
    assert result.email == Email("john.doe@example.com")
    reader_repository.add.assert_called_once_with(result)


def test_rejects_invalid_email(reader_repository, create_reader):
    with pytest.raises(ValueError):
        create_reader.execute(
            first_name="John",
            last_name="Doe",
            email="invalid-email",
        )

    reader_repository.add.assert_not_called()


def test_rejects_empty_first_name(reader_repository, create_reader):
    with pytest.raises(ValueError):
        create_reader.execute(
            first_name=" ",
            last_name="Doe",
            email="john@example.com",
        )

    reader_repository.add.assert_not_called()
