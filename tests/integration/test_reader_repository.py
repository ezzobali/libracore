from uuid import uuid4

from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email
from libracore.infrastructure.persistence.database import Database
from libracore.infrastructure.persistence.models import Base, ReaderModel
from libracore.infrastructure.persistence.reader_repository import (
    ReaderRepositorySqlAlchemy,
)


def test_add_persists_reader_in_database() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    reader = Reader(
        first_name="John",
        last_name="Doe",
        email=Email("john.doe@example.com"),
    )

    with database.session_factory() as session:
        repository = ReaderRepositorySqlAlchemy(session)
        repository.add(reader)
        session.commit()

        saved_reader = session.get(ReaderModel, reader.id)

        assert saved_reader is not None
        assert saved_reader.first_name == "John"
        assert saved_reader.last_name == "Doe"
        assert saved_reader.email == "john.doe@example.com"

    database.dispose()


def test_get_by_id_returns_existing_reader() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    reader = Reader(
        first_name="John",
        last_name="Doe",
        email=Email("john.doe@example.com"),
    )

    with database.session_factory() as session:
        repository = ReaderRepositorySqlAlchemy(session)
        repository.add(reader)
        session.commit()

        result = repository.get_by_id(reader.id)

        assert result is not None
        assert result.id == reader.id
        assert result.first_name == "John"
        assert result.last_name == "Doe"
        assert result.email == Email("john.doe@example.com")

    database.dispose()


def test_get_by_id_returns_none_for_unknown_id() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        repository = ReaderRepositorySqlAlchemy(session)

        result = repository.get_by_id(uuid4())

        assert result is None

    database.dispose()


def test_get_all_returns_all_readers() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    reader_1 = Reader(
        first_name="John",
        last_name="Doe",
        email=Email("john.doe@example.com"),
    )
    reader_2 = Reader(
        first_name="Jane",
        last_name="Smith",
        email=Email("jane.smith@example.com"),
    )

    with database.session_factory() as session:
        repository = ReaderRepositorySqlAlchemy(session)
        repository.add(reader_1)
        repository.add(reader_2)
        session.commit()

        results = repository.get_all()

        assert len(results) == 2
        assert {reader.id for reader in results} == {
            reader_1.id,
            reader_2.id,
        }

    database.dispose()


def test_update_persists_reader_changes() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    reader = Reader(
        first_name="John",
        last_name="Doe",
        email=Email("john.doe@example.com"),
    )

    with database.session_factory() as session:
        repository = ReaderRepositorySqlAlchemy(session)
        repository.add(reader)
        session.commit()

        reader.update_details(
            first_name="Jonathan",
            last_name="Doe",
            email=Email("jonathan.doe@example.com"),
        )
        repository.update(reader)
        session.commit()

        updated_reader = session.get(ReaderModel, reader.id)

        assert updated_reader is not None
        assert updated_reader.first_name == "Jonathan"
        assert updated_reader.email == "jonathan.doe@example.com"

    database.dispose()


def test_get_by_email_returns_existing_reader() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    reader = Reader(
        first_name="John",
        last_name="Doe",
        email=Email("john.doe@example.com"),
    )

    with database.session_factory() as session:
        repository = ReaderRepositorySqlAlchemy(session)
        repository.add(reader)
        session.commit()

        result = repository.get_by_email(Email("john.doe@example.com"))

        assert result is not None
        assert result.id == reader.id
        assert result.email == Email("john.doe@example.com")

    database.dispose()


def test_get_by_email_returns_none_for_unknown_email() -> None:
    database = Database("sqlite:///:memory:")
    Base.metadata.create_all(database.engine)

    with database.session_factory() as session:
        repository = ReaderRepositorySqlAlchemy(session)

        result = repository.get_by_email(Email("unknown@example.com"))

        assert result is None

    database.dispose()
