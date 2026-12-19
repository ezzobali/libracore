from unittest.mock import MagicMock, patch

from libracore.bootstrap import (
    ApplicationContainer,
    create_application_container,
    create_database,
    create_unit_of_work,
)
from libracore.config import Settings


def test_create_database_uses_settings_database_url() -> None:
    settings = Settings(database_url="sqlite:///test.db")

    with patch("libracore.bootstrap.Database") as database_mock:
        create_database(settings)

    database_mock.assert_called_once_with("sqlite:///test.db")


def test_create_unit_of_work_uses_database_session_factory() -> None:
    database = MagicMock()
    expected_session_factory = database.session_factory

    with patch("libracore.bootstrap.SqlAlchemyUnitOfWork") as uow_mock:
        create_unit_of_work(database)

    uow_mock.assert_called_once_with(expected_session_factory)


def test_create_application_container() -> None:
    database = MagicMock()

    with patch(
        "libracore.bootstrap.create_database",
        return_value=database,
    ):
        container = create_application_container(Settings())

    assert isinstance(container, ApplicationContainer)
    assert container.database is database
    assert callable(container.unit_of_work_factory)

    database.create_tables.assert_called_once()


def test_application_container_closes_database() -> None:
    database = MagicMock()
    container = ApplicationContainer(
        database=database,
        unit_of_work_factory=MagicMock(),
    )

    container.close()

    database.dispose.assert_called_once()


def test_unit_of_work_factory_creates_unit_of_work() -> None:
    database = MagicMock()

    with (
        patch(
            "libracore.bootstrap.create_database",
            return_value=database,
        ),
        patch(
            "libracore.bootstrap.create_unit_of_work",
        ) as create_uow_mock,
    ):
        container = create_application_container(Settings())
        container.unit_of_work_factory()

    create_uow_mock.assert_called_once_with(database)
