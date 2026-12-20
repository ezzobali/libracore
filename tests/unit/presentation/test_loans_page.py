from datetime import date
from unittest.mock import Mock

from libracore.application.dto.loan_summary import LoanSummary
from libracore.domain.entities.book import Book
from libracore.domain.entities.loan import Loan
from libracore.domain.entities.reader import Reader
from libracore.domain.exceptions.domain_error import DomainError
from libracore.domain.value_objects.email import Email
from libracore.domain.value_objects.loan_period import LoanPeriod
from libracore.presentation.streamlit.pages.loans import render_loans_page


def create_loan() -> Loan:
    book = Book(
        title="Python Fundamentals",
        author="John Smith",
    )
    reader = Reader(
        first_name="Alice",
        last_name="Dupont",
        email=Email("alice@example.com"),
    )

    return Loan(
        book=book,
        reader=reader,
        period=LoanPeriod(
            start_date=date(2026, 12, 1),
            due_date=date(2026, 12, 31),
        ),
    )


def create_loan_summary(
    title: str = "Python Fundamentals",
    reader: str = "Alice Dupont",
) -> LoanSummary:
    return LoanSummary(
        loan_id=Mock(),
        book_title=title,
        reader_name=reader,
        start_date=date(2026, 12, 1),
        due_date=date(2026, 12, 31),
    )


def create_mock_tab() -> Mock:
    tab = Mock()
    tab.__enter__ = Mock(return_value=tab)
    tab.__exit__ = Mock(return_value=None)
    return tab


def create_mock_context() -> Mock:
    context = Mock()
    context.__enter__ = Mock(return_value=context)
    context.__exit__ = Mock(return_value=None)
    return context


def test_loans_page_displays_active_loans(monkeypatch) -> None:
    loan = create_loan()

    use_cases = Mock()
    use_cases.list_loans.execute.return_value = [loan]
    use_cases.get_overdue_loans.execute.return_value = []
    use_cases.list_books.execute.return_value = []
    use_cases.list_readers.execute.return_value = []

    monkeypatch.setattr("streamlit.title", Mock())
    monkeypatch.setattr("streamlit.caption", Mock())
    monkeypatch.setattr("streamlit.subheader", Mock())
    monkeypatch.setattr("streamlit.info", Mock())
    monkeypatch.setattr("streamlit.warning", Mock())
    monkeypatch.setattr(
        "streamlit.tabs",
        lambda labels: [create_mock_context() for _ in labels],
    )

    monkeypatch.setattr(
        "streamlit.columns",
        lambda count: [create_mock_context() for _ in range(count)],
    )
    render_loans_page(use_cases)

    assert use_cases.list_loans.execute.call_count == 2
    use_cases.get_overdue_loans.execute.assert_called_once()


def test_active_loan_can_be_returned(monkeypatch) -> None:
    loan = create_loan()
    use_cases = Mock()

    use_cases.list_loans.execute.return_value = [loan]
    use_cases.get_overdue_loans.execute.return_value = []
    use_cases.list_books.execute.return_value = []
    use_cases.list_readers.execute.return_value = []

    monkeypatch.setattr("streamlit.title", Mock())
    monkeypatch.setattr("streamlit.caption", Mock())
    monkeypatch.setattr("streamlit.subheader", Mock())
    monkeypatch.setattr("streamlit.info", Mock())
    monkeypatch.setattr("streamlit.warning", Mock())
    monkeypatch.setattr("streamlit.success", Mock())
    monkeypatch.setattr("streamlit.write", Mock())
    monkeypatch.setattr("streamlit.form", lambda *args, **kwargs: create_mock_context())
    monkeypatch.setattr("streamlit.form_submit_button", Mock(return_value=False))
    monkeypatch.setattr("streamlit.checkbox", Mock(return_value=True))
    monkeypatch.setattr("streamlit.button", Mock(return_value=True))
    monkeypatch.setattr(
        "streamlit.tabs",
        lambda labels: [create_mock_context() for _ in labels],
    )
    monkeypatch.setattr(
        "streamlit.columns",
        lambda count: [create_mock_context() for _ in range(count)],
    )
    monkeypatch.setattr("streamlit.container", lambda **kwargs: create_mock_context())

    render_loans_page(use_cases)

    use_cases.return_book.execute.assert_called_once_with(loan.id)


def test_book_is_not_returned_without_confirmation(monkeypatch) -> None:
    loan = create_loan()
    use_cases = Mock()

    use_cases.list_loans.execute.return_value = [loan]
    use_cases.get_overdue_loans.execute.return_value = []
    use_cases.list_books.execute.return_value = []
    use_cases.list_readers.execute.return_value = []

    monkeypatch.setattr("streamlit.title", Mock())
    monkeypatch.setattr("streamlit.caption", Mock())
    monkeypatch.setattr("streamlit.subheader", Mock())
    monkeypatch.setattr("streamlit.info", Mock())
    monkeypatch.setattr("streamlit.warning", Mock())
    monkeypatch.setattr("streamlit.write", Mock())
    monkeypatch.setattr("streamlit.success", Mock())
    monkeypatch.setattr("streamlit.error", Mock())
    monkeypatch.setattr("streamlit.checkbox", Mock(return_value=False))
    monkeypatch.setattr("streamlit.button", Mock(return_value=False))
    monkeypatch.setattr("streamlit.form_submit_button", Mock(return_value=False))
    monkeypatch.setattr("streamlit.form", lambda *args, **kwargs: create_mock_context())
    monkeypatch.setattr("streamlit.container", lambda **kwargs: create_mock_context())
    monkeypatch.setattr(
        "streamlit.tabs",
        lambda labels: [create_mock_context() for _ in labels],
    )
    monkeypatch.setattr(
        "streamlit.columns",
        lambda count: [create_mock_context() for _ in range(count)],
    )

    render_loans_page(use_cases)

    use_cases.return_book.execute.assert_not_called()


def test_return_book_displays_domain_error(monkeypatch) -> None:
    loan = create_loan()
    use_cases = Mock()
    use_cases.list_loans.execute.return_value = [loan]
    use_cases.get_overdue_loans.execute.return_value = []
    use_cases.list_books.execute.return_value = []
    use_cases.list_readers.execute.return_value = []
    use_cases.return_book.execute.side_effect = DomainError("Return failed")

    error_mock = Mock()

    monkeypatch.setattr("streamlit.title", Mock())
    monkeypatch.setattr("streamlit.caption", Mock())
    monkeypatch.setattr("streamlit.subheader", Mock())
    monkeypatch.setattr("streamlit.info", Mock())
    monkeypatch.setattr("streamlit.warning", Mock())
    monkeypatch.setattr("streamlit.write", Mock())
    monkeypatch.setattr("streamlit.success", Mock())
    monkeypatch.setattr("streamlit.error", error_mock)
    monkeypatch.setattr("streamlit.checkbox", Mock(return_value=True))
    monkeypatch.setattr("streamlit.button", Mock(return_value=True))
    monkeypatch.setattr("streamlit.form_submit_button", Mock(return_value=False))
    monkeypatch.setattr("streamlit.form", lambda *args, **kwargs: create_mock_context())
    monkeypatch.setattr("streamlit.container", lambda **kwargs: create_mock_context())
    monkeypatch.setattr(
        "streamlit.tabs",
        lambda labels: [create_mock_context() for _ in labels],
    )
    monkeypatch.setattr(
        "streamlit.columns",
        lambda count: [create_mock_context() for _ in range(count)],
    )

    render_loans_page(use_cases)

    use_cases.return_book.execute.assert_called_once_with(loan.id)
    error_mock.assert_called_once_with("Return failed")
