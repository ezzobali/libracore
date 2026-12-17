from datetime import date
from unittest.mock import create_autospec

from libracore.application.interfaces.clock import Clock
from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.application.use_cases.get_overdue_loans import GetOverdueLoans
from libracore.domain.entities.loan import Loan


def test_get_overdue_loans_returns_overdue_loans() -> None:
    repository = create_autospec(LoanRepository, instance=True)
    clock = create_autospec(Clock, instance=True)

    reference_date = date(2026, 12, 17)
    expected_loans = [
        create_autospec(Loan, instance=True),
        create_autospec(Loan, instance=True),
    ]

    clock.today.return_value = reference_date
    repository.get_overdue.return_value = expected_loans

    use_case = GetOverdueLoans(repository, clock)
    result = use_case.execute()

    clock.today.assert_called_once_with()
    repository.get_overdue.assert_called_once_with(reference_date)
    assert result == expected_loans


def test_get_overdue_loans_returns_empty_list_when_none_exist() -> None:
    repository = create_autospec(LoanRepository, instance=True)
    clock = create_autospec(Clock, instance=True)

    reference_date = date(2026, 12, 17)

    clock.today.return_value = reference_date
    repository.get_overdue.return_value = []

    use_case = GetOverdueLoans(repository, clock)
    result = use_case.execute()

    repository.get_overdue.assert_called_once_with(reference_date)
    assert result == []
