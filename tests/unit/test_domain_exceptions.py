import pytest

from libracore.domain.exceptions.archived_entity_error import ArchivedEntityError
from libracore.domain.exceptions.book_not_available_error import (
    BookNotAvailableError,
)
from libracore.domain.exceptions.domain_error import DomainError
from libracore.domain.exceptions.invalid_loan_error import InvalidLoanError


def test_domain_error_is_exception() -> None:
    error = DomainError("Domain error")

    assert isinstance(error, Exception)
    assert str(error) == "Domain error"


def test_invalid_loan_error_inherits_domain_error() -> None:
    error = InvalidLoanError("Invalid loan")

    assert isinstance(error, DomainError)
    assert str(error) == "Invalid loan"


def test_book_not_available_error_inherits_domain_error() -> None:
    error = BookNotAvailableError("Book unavailable")

    assert isinstance(error, DomainError)
    assert str(error) == "Book unavailable"


def test_archived_entity_error_inherits_domain_error() -> None:
    error = ArchivedEntityError("Archived entity")

    assert isinstance(error, DomainError)
    assert str(error) == "Archived entity"


def test_domain_error_can_be_caught_as_exception() -> None:
    with pytest.raises(DomainError):
        raise InvalidLoanError("Invalid loan")
