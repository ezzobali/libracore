from unittest.mock import create_autospec

from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.application.use_cases.list_loans import ListLoans
from libracore.domain.entities.loan import Loan


def test_list_loans_returns_all_loans() -> None:
    repository = create_autospec(LoanRepository, instance=True)
    expected_loans = [
        create_autospec(Loan, instance=True),
        create_autospec(Loan, instance=True),
    ]
    repository.get_all.return_value = expected_loans

    use_case = ListLoans(repository)
    result = use_case.execute()

    repository.get_all.assert_called_once_with()
    assert result == expected_loans


def test_list_loans_returns_empty_list_when_no_loans_exist() -> None:
    repository = create_autospec(LoanRepository, instance=True)
    repository.get_all.return_value = []

    use_case = ListLoans(repository)
    result = use_case.execute()

    repository.get_all.assert_called_once_with()
    assert result == []
