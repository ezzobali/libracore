from dataclasses import dataclass, field
from datetime import date, datetime
from uuid import UUID, uuid4

from libracore.domain.entities.book import Book
from libracore.domain.entities.reader import Reader
from libracore.domain.value_objects.loan_period import LoanPeriod


@dataclass(eq=False, slots=True)
class Loan:
    book: Book
    reader: Reader
    period: LoanPeriod
    id: UUID = field(default_factory=uuid4)
    returned_at: date | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.book, Book):
            raise TypeError("Loan book must be a Book entity.")

        if not isinstance(self.reader, Reader):
            raise TypeError("Loan reader must be a Reader entity.")

        if not isinstance(self.period, LoanPeriod):
            raise TypeError("Loan period must be a LoanPeriod value object.")

    @property
    def is_returned(self) -> bool:
        return self.returned_at is not None

    def return_book(self, returned_at: date) -> None:
        if isinstance(returned_at, datetime) or not isinstance(returned_at, date):
            raise TypeError("Return date must be a date, not a datetime.")

        if self.is_returned:
            raise ValueError("This loan has already been returned.")

        if returned_at < self.period.start_date:
            raise ValueError("Return date cannot precede the loan start date.")

        self.returned_at = returned_at

    def is_overdue(self, reference_date: date) -> bool:
        if isinstance(reference_date, datetime) or not isinstance(reference_date, date):
            raise TypeError("Reference date must be a date, not a datetime.")

        return not self.is_returned and reference_date > self.period.due_date

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Loan):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
