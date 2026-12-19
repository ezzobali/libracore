from unittest.mock import Mock, create_autospec
from uuid import uuid4

from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.get_loan_by_id import GetLoanById
from libracore.domain.entities.loan import Loan


def test_get_loan_by_id_returns_loan_when_found() -> None:
    uow = create_autospec(UnitOfWork, instance=True)
    uow.__enter__.return_value = uow
    uow.loans = create_autospec(LoanRepository, instance=True)
    factory = Mock(return_value=uow)

    loan_id = uuid4()
    expected_loan = create_autospec(Loan, instance=True)
    uow.loans.get_by_id.return_value = expected_loan

    use_case = GetLoanById(factory)
    result = use_case.execute(loan_id)

    uow.loans.get_by_id.assert_called_once_with(loan_id)
    assert result is expected_loan
    uow.commit.assert_not_called()


def test_get_loan_by_id_returns_none_when_not_found() -> None:
    uow = create_autospec(UnitOfWork, instance=True)
    uow.__enter__.return_value = uow
    uow.loans = create_autospec(LoanRepository, instance=True)
    factory = Mock(return_value=uow)

    loan_id = uuid4()
    uow.loans.get_by_id.return_value = None

    use_case = GetLoanById(factory)
    result = use_case.execute(loan_id)

    uow.loans.get_by_id.assert_called_once_with(loan_id)
    assert result is None
    uow.commit.assert_not_called()
