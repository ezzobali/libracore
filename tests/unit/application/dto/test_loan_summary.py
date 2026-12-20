from datetime import date
from uuid import uuid4

from libracore.application.dto.loan_summary import LoanSummary


def test_loan_summary_stores_loan_information() -> None:
    loan_id = uuid4()
    book_title = "Clean Code"
    reader_name = "Alice Dupont"
    start_date = date(2026, 12, 1)
    due_date = date(2026, 12, 31)

    summary = LoanSummary(
        loan_id=loan_id,
        book_title=book_title,
        reader_name=reader_name,
        start_date=start_date,
        due_date=due_date,
    )

    assert summary.loan_id == loan_id
    assert summary.book_title == book_title
    assert summary.reader_name == reader_name
    assert summary.start_date == start_date
    assert summary.due_date == due_date


def test_loan_summary_is_immutable() -> None:
    summary = LoanSummary(
        loan_id=uuid4(),
        book_title="Clean Code",
        reader_name="Alice Dupont",
        start_date=date(2026, 12, 1),
        due_date=date(2026, 12, 31),
    )

    try:
        summary.book_title = "Refactoring"
    except AttributeError:
        pass
    else:
        raise AssertionError("LoanSummary should be immutable.")
