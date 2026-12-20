"""Loans management page."""

import streamlit as st

from libracore.domain.exceptions.domain_error import DomainError
from libracore.presentation.streamlit.container import (
    get_application_container,
)
from libracore.presentation.streamlit.dependencies import (
    LoanUseCases,
    create_loan_use_cases,
)


def render_active_loans(use_cases: LoanUseCases) -> None:
    """Display active loans and allow books to be returned."""
    st.subheader("Active loans")

    loans = [loan for loan in use_cases.list_loans.execute() if not loan.is_returned]

    if not loans:
        st.info("No active loans.")
        return

    for loan in loans:
        with st.container(border=True):
            col1, col2 = st.columns(2)

            with col1:
                st.write(f"**Book:** {loan.book.title}")
                st.write(
                    f"**Reader:** {loan.reader.first_name} {loan.reader.last_name}"
                )

            with col2:
                st.write(f"**Borrowed:** {loan.period.start_date:%d/%m/%Y}")
                st.write(f"**Due date:** {loan.period.due_date:%d/%m/%Y}")

            confirmed = st.checkbox(
                "Confirm book return",
                key=f"confirm_return_{loan.id}",
            )

            if st.button(
                "Return book",
                key=f"return_book_{loan.id}",
                disabled=not confirmed,
            ):
                try:
                    use_cases.return_book.execute(loan.id)
                    st.success(f"'{loan.book.title}' returned successfully.")
                    st.rerun()
                except (DomainError, ValueError) as error:
                    st.error(str(error))


def render_overdue_loans(use_cases: LoanUseCases) -> None:
    """Display overdue loans."""
    st.subheader("Overdue loans")

    loans = use_cases.get_overdue_loans.execute()

    if not loans:
        st.success("No overdue loans.")
        return

    for loan in loans:
        with st.container(border=True):
            st.write(f"**Book:** {loan.book.title}")
            st.write(f"**Reader:** {loan.reader.first_name} {loan.reader.last_name}")
            st.warning(f"Due date: {loan.period.due_date:%d/%m/%Y}")


def render_create_loan_form(use_cases: LoanUseCases) -> None:
    """Display the form for creating a new loan."""
    st.subheader("Create a new loan")

    books = [book for book in use_cases.list_books.execute() if not book.is_archived]
    readers = [
        reader for reader in use_cases.list_readers.execute() if not reader.is_archived
    ]

    active_loans = [
        loan for loan in use_cases.list_loans.execute() if not loan.is_returned
    ]
    borrowed_book_ids = {loan.book.id for loan in active_loans}

    available_books = [book for book in books if book.id not in borrowed_book_ids]

    if not available_books:
        st.info("No books are currently available.")
        return

    if not readers:
        st.info("No active readers available.")
        return

    with st.form("create_loan_form"):
        selected_book = st.selectbox(
            "Available book",
            options=available_books,
            format_func=lambda book: f"{book.title} — {book.author}",
        )
        selected_reader = st.selectbox(
            "Reader",
            options=readers,
            format_func=lambda reader: (
                f"{reader.first_name} {reader.last_name} ({reader.email.value})"
            ),
        )

        submitted = st.form_submit_button("Create loan")

    if submitted:
        try:
            loan = use_cases.create_loan.execute(
                book_id=selected_book.id,
                reader_id=selected_reader.id,
            )

            st.session_state["loan_success_message"] = (
                f"Loan created successfully. Due date: {loan.period.due_date:%d/%m/%Y}"
            )
            st.session_state["loans_active_tab"] = True
            st.rerun()

        except (DomainError, ValueError) as error:
            st.error(str(error))


def render_loans_page(use_cases: LoanUseCases) -> None:
    """Render the loans management page."""
    st.title("Loans Management")
    st.caption("Manage book loans and returns.")

    if "loan_success_message" in st.session_state:
        st.success(st.session_state.pop("loan_success_message"))

    active_tab, create_tab, overdue_tab = st.tabs(
        ["Active loans", "New loan", "Overdue loans"]
    )

    with active_tab:
        render_active_loans(use_cases)

    with create_tab:
        render_create_loan_form(use_cases)

    with overdue_tab:
        render_overdue_loans(use_cases)


def main() -> None:
    """Initialize and render the loans page."""
    container = get_application_container()
    use_cases = create_loan_use_cases(container)
    render_loans_page(use_cases)


if __name__ == "__main__":
    main()
