from unittest.mock import Mock, create_autospec
from uuid import uuid4

from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork
from libracore.application.use_cases.get_book_loan_history import GetBookLoanHistory


def create_unit_of_work() -> tuple[Mock, Mock]:
    uow = create_autospec(UnitOfWork, instance=True)
    uow.__enter__.return_value = uow
    uow.loans = create_autospec(LoanRepository, instance=True)
    factory = Mock(return_value=uow)
    return factory, uow


def test_returns_book_loan_history() -> None:
    book_id = uuid4()
    expected_loans = [object(), object()]
    factory, uow = create_unit_of_work()

    uow.loans.get_history_by_book_id.return_value = expected_loans

    use_case = GetBookLoanHistory(factory)

    result = use_case.execute(book_id)

    assert result == expected_loans
    factory.assert_called_once_with()
    uow.loans.get_history_by_book_id.assert_called_once_with(book_id)
    uow.commit.assert_not_called()


def test_returns_empty_list_when_book_has_no_loan_history() -> None:
    book_id = uuid4()
    factory, uow = create_unit_of_work()

    uow.loans.get_history_by_book_id.return_value = []

    use_case = GetBookLoanHistory(factory)

    result = use_case.execute(book_id)

    assert result == []
    uow.loans.get_history_by_book_id.assert_called_once_with(book_id)
    uow.commit.assert_not_called()
