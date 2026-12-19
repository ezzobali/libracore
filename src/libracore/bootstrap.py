from collections.abc import Callable
from dataclasses import dataclass

from libracore.config import Settings
from libracore.infrastructure.persistence.database import Database
from libracore.infrastructure.persistence.unit_of_work import (
    SqlAlchemyUnitOfWork,
)


@dataclass(slots=True)
class ApplicationContainer:
    """Hold the shared application infrastructure."""

    database: Database
    unit_of_work_factory: Callable[[], SqlAlchemyUnitOfWork]

    def close(self) -> None:
        """Release application infrastructure resources."""
        self.database.dispose()


def create_database(settings: Settings) -> Database:
    """Create the application database from the provided settings."""
    return Database(settings.database_url)


def create_unit_of_work(
    database: Database,
) -> SqlAlchemyUnitOfWork:
    """Create a unit of work using the database session factory."""
    return SqlAlchemyUnitOfWork(database.session_factory)


def create_application_container(
    settings: Settings,
) -> ApplicationContainer:
    """Build the application infrastructure dependencies."""
    database = create_database(settings)
    database.create_tables()

    return ApplicationContainer(
        database=database,
        unit_of_work_factory=lambda: create_unit_of_work(database),
    )
