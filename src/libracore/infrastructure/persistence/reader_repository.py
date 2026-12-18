from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.email import Email
from libracore.infrastructure.persistence.models import ReaderModel


class ReaderRepositorySqlAlchemy(ReaderRepository):
    """SQLAlchemy implementation of the reader repository."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, reader: Reader) -> None:
        model = ReaderModel(
            id=reader.id,
            first_name=reader.first_name,
            last_name=reader.last_name,
            email=str(reader.email),
            is_archived=reader.is_archived,
        )
        self.session.add(model)

    def get_by_id(self, reader_id: UUID) -> Reader | None:
        model = self.session.get(ReaderModel, reader_id)

        if model is None:
            return None

        return Reader(
            id=model.id,
            first_name=model.first_name,
            last_name=model.last_name,
            email=Email(model.email),
            is_archived=model.is_archived,
        )

    def get_all(self) -> list[Reader]:
        statement = select(ReaderModel)
        models = self.session.scalars(statement).all()

        return [
            Reader(
                id=model.id,
                first_name=model.first_name,
                last_name=model.last_name,
                email=Email(model.email),
                is_archived=model.is_archived,
            )
            for model in models
        ]

    def update(self, reader: Reader) -> None:
        model = self.session.get(ReaderModel, reader.id)

        if model is None:
            raise LookupError(f"Reader with id {reader.id} not found")

        model.first_name = reader.first_name
        model.last_name = reader.last_name
        model.email = str(reader.email)
        model.is_archived = reader.is_archived

    def get_by_email(self, email: Email) -> Reader | None:
        statement = select(ReaderModel).where(ReaderModel.email == str(email))
        model = self.session.scalar(statement)

        if model is None:
            return None

        return Reader(
            id=model.id,
            first_name=model.first_name,
            last_name=model.last_name,
            email=Email(model.email),
            is_archived=model.is_archived,
        )
