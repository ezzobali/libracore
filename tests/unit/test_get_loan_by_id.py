from unittest.mock import create_autospec
from uuid import uuid4

from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.application.use_cases.get_loan_by_id import GetLoanById
from libracore.domain.entities.loan import Loan


def test_get_loan_by_id_returns_loan_when_found() -> None:
    repository = create_autospec(LoanRepository, instance=True)
    loan_id = uuid4()
    expected_loan = create_autospec(Loan, instance=True)

    repository.get_by_id.return_value = expected_loan

    use_case = GetLoanById(repository)
    result = use_case.execute(loan_id)

    repository.get_by_id.assert_called_once_with(loan_id)
    assert result is expected_loan


def test_get_loan_by_id_returns_none_when_not_found() -> None:
    repository = create_autospec(LoanRepository, instance=True)
    loan_id = uuid4()

    repository.get_by_id.return_value = None

    use_case = GetLoanById(repository)
    result = use_case.execute(loan_id)

    repository.get_by_id.assert_called_once_with(loan_id)
    assert result is None
