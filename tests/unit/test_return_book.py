from datetime import date
from unittest.mock import create_autospec
from uuid import uuid4

import pytest

from libracore.application.exceptions.loan_not_found_error import LoanNotFoundError
from libracore.application.interfaces.clock import Clock
from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.application.use_cases.return_book import ReturnBook
from libracore.domain.entities.loan import Loan


def test_return_book_updates_loan() -> None:
    repository = create_autospec(LoanRepository, instance=True)
    clock = create_autospec(Clock, instance=True)
    loan = create_autospec(Loan, instance=True)
    loan_id = uuid4()
    return_date = date(2026, 12, 17)

    repository.get_by_id.return_value = loan
    clock.today.return_value = return_date

    use_case = ReturnBook(repository, clock)
    result = use_case.execute(loan_id)

    repository.get_by_id.assert_called_once_with(loan_id)
    clock.today.assert_called_once_with()
    loan.return_book.assert_called_once_with(return_date)
    repository.update.assert_called_once_with(loan)
    assert result is loan


def test_return_book_raises_error_when_loan_not_found() -> None:
    repository = create_autospec(LoanRepository, instance=True)
    clock = create_autospec(Clock, instance=True)
    loan_id = uuid4()

    repository.get_by_id.return_value = None

    use_case = ReturnBook(repository, clock)

    with pytest.raises(LoanNotFoundError):
        use_case.execute(loan_id)

    clock.today.assert_not_called()
    repository.update.assert_not_called()


def test_return_book_propagates_error_when_already_returned() -> None:
    repository = create_autospec(LoanRepository, instance=True)
    clock = create_autospec(Clock, instance=True)
    loan = create_autospec(Loan, instance=True)
    loan_id = uuid4()
    return_date = date(2026, 12, 17)

    repository.get_by_id.return_value = loan
    clock.today.return_value = return_date
    loan.return_book.side_effect = ValueError("This loan has already been returned.")

    use_case = ReturnBook(repository, clock)

    with pytest.raises(ValueError, match="already been returned"):
        use_case.execute(loan_id)

    repository.update.assert_not_called()
