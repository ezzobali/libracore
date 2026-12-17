from unittest.mock import create_autospec
from uuid import uuid4

from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.application.use_cases.get_book_loan_history import GetBookLoanHistory


def test_returns_book_loan_history() -> None:
    book_id = uuid4()
    expected_loans = [object(), object()]
    repository = create_autospec(LoanRepository)
    repository.get_history_by_book_id.return_value = expected_loans

    use_case = GetBookLoanHistory(repository)

    result = use_case.execute(book_id)

    assert result == expected_loans
    repository.get_history_by_book_id.assert_called_once_with(book_id)


def test_returns_empty_list_when_book_has_no_loan_history() -> None:
    book_id = uuid4()
    repository = create_autospec(LoanRepository)
    repository.get_history_by_book_id.return_value = []

    use_case = GetBookLoanHistory(repository)

    result = use_case.execute(book_id)

    assert result == []
    repository.get_history_by_book_id.assert_called_once_with(book_id)
