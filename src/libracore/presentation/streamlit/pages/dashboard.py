"""Dashboard page for LibraCore."""

import streamlit as st

from libracore.application.use_cases.dashboard.get_dashboard_statistics import (
    GetDashboardStatistics,
)
from libracore.infrastructure.time.system_clock import SystemClock
from libracore.presentation.streamlit.container import (
    get_application_container,
)


def render_dashboard_page(
    get_dashboard_statistics: GetDashboardStatistics,
) -> None:
    """Render the library dashboard."""

    st.title("Library Dashboard")
    st.caption("Overview of library activity and statistics.")

    statistics = get_dashboard_statistics.execute()

    st.subheader("Library statistics")

    col1, col2, col3, col4, col5 = st.columns(5)

    metrics = [
        ("Total books", statistics.total_books),
        ("Active readers", statistics.active_readers),
        ("Active loans", statistics.active_loans),
        ("Overdue loans", statistics.overdue_loans),
        ("Available books", statistics.available_books),
    ]

    for column, (label, value) in zip(
        [col1, col2, col3, col4, col5],
        metrics,
        strict=True,
    ):
        column.metric(label, value)

    st.divider()

    recent_col, overdue_col = st.columns(2)

    with recent_col:
        st.subheader("Recent loans")

        if not statistics.recent_loans:
            st.info("No loans recorded yet.")
        else:
            for loan in statistics.recent_loans:
                with st.container(border=True):
                    st.write(f"**{loan.book_title}**")
                    st.write(f"Reader: {loan.reader_name}")
                    st.caption(
                        f"Borrowed: {loan.start_date:%d/%m/%Y} "
                        f"| Due: {loan.due_date:%d/%m/%Y}"
                    )

    with overdue_col:
        st.subheader("Overdue loans")

        if not statistics.overdue_loan_summaries:
            st.success("No overdue loans.")
        else:
            for loan in statistics.overdue_loan_summaries:
                with st.container(border=True):
                    st.write(f"**{loan.book_title}**")
                    st.write(f"Reader: {loan.reader_name}")
                    st.caption(f"Due date: {loan.due_date:%d/%m/%Y}")
                    st.warning("Overdue")


def main() -> None:
    container = get_application_container()

    use_case = GetDashboardStatistics(
        unit_of_work_factory=container.unit_of_work_factory,
        clock=SystemClock(),
    )

    render_dashboard_page(use_case)


if __name__ == "__main__":
    main()
