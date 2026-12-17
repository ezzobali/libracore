from datetime import date
from typing import get_type_hints
from uuid import UUID

from libracore.application.interfaces.loan_repository import LoanRepository


def test_loan_repository_is_a_protocol() -> None:
    assert getattr(LoanRepository, "_is_protocol", False) is True


def test_loan_repository_defines_required_methods() -> None:
    expected_methods = {
        "add",
        "get_by_id",
        "get_all",
        "get_active_by_book_id",
        "get_active_by_reader_id",
        "get_overdue",
        "get_history_by_reader_id",
        "get_history_by_book_id",
        "update",
    }

    actual_methods = {
        name
        for name in expected_methods
        if callable(getattr(LoanRepository, name, None))
    }

    assert actual_methods == expected_methods


def test_loan_repository_add_accepts_loan() -> None:
    hints = get_type_hints(LoanRepository.add)
    assert hints["loan"].__name__ == "Loan"


def test_loan_repository_get_by_id_accepts_uuid() -> None:
    hints = get_type_hints(LoanRepository.get_by_id)
    assert hints["loan_id"] is UUID


def test_loan_repository_get_overdue_accepts_date() -> None:
    hints = get_type_hints(LoanRepository.get_overdue)
    assert hints["reference_date"] is date
