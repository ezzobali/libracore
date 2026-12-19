from collections.abc import Callable
from uuid import UUID

from libracore.application.exceptions.reader_not_found_error import (
    ReaderNotFoundError,
)
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email


class UpdateReader:
    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

    def execute(
        self,
        reader_id: UUID,
        first_name: str,
        last_name: str,
        email: str,
    ) -> Reader:
        validated_email = Email(email)

        with self._unit_of_work_factory() as uow:
            reader = uow.readers.get_by_id(reader_id)

            if reader is None:
                raise ReaderNotFoundError(f"Reader with id {reader_id} was not found.")

            reader.update_details(
                first_name=first_name,
                last_name=last_name,
                email=validated_email,
            )

            uow.readers.update(reader)
            uow.commit()

            return reader
