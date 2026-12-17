from unittest.mock import create_autospec
from uuid import uuid4

from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.application.use_cases.get_reader_loan_history import (
    GetReaderLoanHistory,
)


def test_returns_reader_loan_history() -> None:
    reader_id = uuid4()
    expected_loans = [object(), object()]
    repository = create_autospec(LoanRepository)
    repository.get_history_by_reader_id.return_value = expected_loans

    use_case = GetReaderLoanHistory(repository)

    result = use_case.execute(reader_id)

    assert result == expected_loans
    repository.get_history_by_reader_id.assert_called_once_with(reader_id)


def test_returns_empty_list_when_reader_has_no_loan_history() -> None:
    reader_id = uuid4()
    repository = create_autospec(LoanRepository)
    repository.get_history_by_reader_id.return_value = []

    use_case = GetReaderLoanHistory(repository)

    result = use_case.execute(reader_id)

    assert result == []
    repository.get_history_by_reader_id.assert_called_once_with(reader_id)
