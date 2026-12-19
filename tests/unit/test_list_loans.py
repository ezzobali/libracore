from unittest.mock import Mock, create_autospec

from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.list_loans import ListLoans
from libracore.domain.entities.loan import Loan


def test_list_loans_returns_all_loans() -> None:
    uow = create_autospec(UnitOfWork, instance=True)
    uow.__enter__.return_value = uow
    uow.loans = create_autospec(LoanRepository, instance=True)
    factory = Mock(return_value=uow)

    expected_loans = [
        create_autospec(Loan, instance=True),
        create_autospec(Loan, instance=True),
    ]
    uow.loans.get_all.return_value = expected_loans

    use_case = ListLoans(factory)
    result = use_case.execute()

    uow.loans.get_all.assert_called_once_with()
    assert result == expected_loans
    uow.commit.assert_not_called()


def test_list_loans_returns_empty_list_when_no_loans_exist() -> None:
    uow = create_autospec(UnitOfWork, instance=True)
    uow.__enter__.return_value = uow
    uow.loans = create_autospec(LoanRepository, instance=True)
    factory = Mock(return_value=uow)

    uow.loans.get_all.return_value = []

    use_case = ListLoans(factory)
    result = use_case.execute()

    uow.loans.get_all.assert_called_once_with()
    assert result == []
    uow.commit.assert_not_called()
