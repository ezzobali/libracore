from datetime import date
from unittest.mock import Mock, create_autospec

from libracore.application.interfaces.clock import Clock
from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.get_overdue_loans import GetOverdueLoans
from libracore.domain.entities.loan import Loan


def create_unit_of_work() -> tuple[Mock, Mock]:
    uow = create_autospec(UnitOfWork, instance=True)
    uow.__enter__.return_value = uow
    uow.loans = create_autospec(LoanRepository, instance=True)
    factory = Mock(return_value=uow)
    return factory, uow


def test_get_overdue_loans_returns_overdue_loans() -> None:
    factory, uow = create_unit_of_work()
    clock = create_autospec(Clock, instance=True)

    reference_date = date(2026, 12, 17)
    expected_loans = [
        create_autospec(Loan, instance=True),
        create_autospec(Loan, instance=True),
    ]

    clock.today.return_value = reference_date
    uow.loans.get_overdue.return_value = expected_loans

    use_case = GetOverdueLoans(factory, clock)
    result = use_case.execute()

    factory.assert_called_once_with()
    clock.today.assert_called_once_with()
    uow.loans.get_overdue.assert_called_once_with(reference_date)
    uow.commit.assert_not_called()
    assert result == expected_loans


def test_get_overdue_loans_returns_empty_list_when_none_exist() -> None:
    factory, uow = create_unit_of_work()
    clock = create_autospec(Clock, instance=True)

    reference_date = date(2026, 12, 17)

    clock.today.return_value = reference_date
    uow.loans.get_overdue.return_value = []

    use_case = GetOverdueLoans(factory, clock)
    result = use_case.execute()

    uow.loans.get_overdue.assert_called_once_with(reference_date)
    uow.commit.assert_not_called()
    assert result == []
