from dataclasses import dataclass, field
from uuid import UUID, uuid4

from libracore.domain.value_objects.email import Email


@dataclass(eq=False, slots=True)
class Reader:
    first_name: str
    last_name: str
    email: Email
    id: UUID = field(default_factory=uuid4)
    is_archived: bool = False

    def __post_init__(self) -> None:
        self.first_name = self.first_name.strip()
        self.last_name = self.last_name.strip()

        if not self.first_name:
            raise ValueError("Reader first name cannot be empty.")

        if not self.last_name:
            raise ValueError("Reader last name cannot be empty.")

        if not isinstance(self.email, Email):
            raise TypeError("Reader email must be an Email value object.")

    def archive(self) -> None:
        self.is_archived = True

    def restore(self) -> None:
        self.is_archived = False

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Reader):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
