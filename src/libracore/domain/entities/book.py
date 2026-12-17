from dataclasses import dataclass, field
from uuid import UUID, uuid4

from libracore.domain.value_objects.isbn import ISBN


@dataclass(eq=False, slots=True)
class Book:
    title: str
    author: str
    isbn: ISBN | None = None
    id: UUID = field(default_factory=uuid4)
    is_archived: bool = False

    def __post_init__(self) -> None:
        self.title = self.title.strip()
        self.author = self.author.strip()

        if not self.title:
            raise ValueError("Book title cannot be empty.")

        if not self.author:
            raise ValueError("Book author cannot be empty.")

    def archive(self) -> None:
        self.is_archived = True

    def restore(self) -> None:
        self.is_archived = False

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Book):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    def update_details(self, title: str, author: str) -> None:
        """Update the book's descriptive information."""
        normalized_title = title.strip()
        normalized_author = author.strip()

        if not normalized_title:
            raise ValueError("title cannot be empty")

        if not normalized_author:
            raise ValueError("author cannot be empty")

        self.title = normalized_title
        self.author = normalized_author
