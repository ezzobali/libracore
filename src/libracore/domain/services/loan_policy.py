from collections.abc import Sequence
from dataclasses import dataclass

from libracore.domain.entities.book import Book
from libracore.domain.entities.loan import Loan
from libracore.domain.entities.reader import Reader
from libracore.domain.exceptions.archived_entity_error import ArchivedEntityError
from libracore.domain.exceptions.book_not_available_error import (
    BookNotAvailableError,
)
from libracore.domain.exceptions.invalid_loan_error import InvalidLoanError
from libracore.domain.value_objects.loan_period import LoanPeriod


@dataclass(frozen=True, slots=True)
class LoanPolicy:
    max_loan_days: int = 30

    def __post_init__(self) -> None:
        if self.max_loan_days <= 0:
            raise ValueError("Maximum loan duration must be greater than zero.")

    def is_valid(self, period: LoanPeriod) -> bool:
        return period.duration_days <= self.max_loan_days

    def can_borrow(
        self,
        book: Book,
        reader: Reader,
        period: LoanPeriod,
        existing_loans: Sequence[Loan],
    ) -> bool:
        try:
            self.validate_borrow(book, reader, period, existing_loans)
        except (
            ArchivedEntityError,
            BookNotAvailableError,
            InvalidLoanError,
        ):
            return False

        return True

    def validate_borrow(
        self,
        book: Book,
        reader: Reader,
        period: LoanPeriod,
        existing_loans: Sequence[Loan],
    ) -> None:
        if book.is_archived:
            raise ArchivedEntityError("Cannot borrow an archived book.")

        if reader.is_archived:
            raise ArchivedEntityError("An archived reader cannot borrow books.")

        if not self.is_valid(period):
            raise InvalidLoanError(
                f"Loan duration cannot exceed {self.max_loan_days} days."
            )

        has_active_loan = any(
            loan.book.id == book.id and not loan.is_returned for loan in existing_loans
        )

        if has_active_loan:
            raise BookNotAvailableError("This book already has an active loan.")
