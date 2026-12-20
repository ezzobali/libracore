"""Dashboard page for LibraCore."""

import streamlit as st

from libracore.application.use_cases.dashboard.get_dashboard_statistics import (
    GetDashboardStatistics,
)
from libracore.infrastructure.time.system_clock import SystemClock
from libracore.presentation.streamlit.container import (
    get_application_container,
)


def render_status_badge(label: str, status: str) -> None:
    """Render a readable status badge with explicit colors."""

    styles = {
        "success": {
            "background": "#244832",
            "color": "#FFFFFF",
            "border": "#5B9B6A",
        },
        "danger": {
            "background": "#512B2B",
            "color": "#FFE3E0",
            "border": "#A85D57",
        },
    }

    style = styles[status]

    st.markdown(
        f"""
        <div style="
            display: inline-block;
            padding: 7px 14px;
            border-radius: 8px;
            background-color: {style["background"]};
            color: {style["color"]};
            border: 1px solid {style["border"]};
            font-weight: 700;
            font-size: 14px;
        ">
            {label}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_card(label: str, value: int, icon: str) -> None:
    """Render a dashboard metric."""

    st.metric(
        label=f"{icon} {label}",
        value=value,
        border=True,
    )


def render_loan_card(
    book_title: str,
    reader_name: str,
    start_date: str,
    due_date: str,
    overdue: bool = False,
) -> None:
    """Render an individual loan card."""

    with st.container(border=True):
        col1, col2 = st.columns([4, 1])

        with col1:
            st.markdown(f"**📖 {book_title}**")
            st.caption(f"👤 {reader_name}")
            st.caption(f"Borrowed: {start_date}  ·  Due: {due_date}")

        with col2:
            if overdue:
                render_status_badge("Overdue", "danger")
            else:
                render_status_badge("Active", "success")


def render_dashboard_page(
    get_dashboard_statistics: GetDashboardStatistics,
) -> None:
    """Render the library dashboard."""

    statistics = get_dashboard_statistics.execute()

    st.title("📚 Library Dashboard")
    st.caption("Your library overview, all in one place.")

    st.divider()

    st.subheader("Library statistics")

    metrics = [
        ("Total books", statistics.total_books),
        ("Active readers", statistics.active_readers),
        ("Active loans", statistics.active_loans),
        ("Overdue loans", statistics.overdue_loans),
        ("Available books", statistics.available_books),
    ]

    columns = st.columns(5)

    for column, (label, value) in zip(
        columns,
        metrics,
        strict=True,
    ):
        column.metric(label, value)

    st.divider()

    recent_col, overdue_col = st.columns(2)

    with recent_col:
        st.subheader("📖 Recent loans")
        st.caption("Latest borrowing activity")

        if not statistics.recent_loans:
            st.info("No loans recorded yet.")
        else:
            for loan in statistics.recent_loans:
                render_loan_card(
                    book_title=loan.book_title,
                    reader_name=loan.reader_name,
                    start_date=loan.start_date.strftime("%d/%m/%Y"),
                    due_date=loan.due_date.strftime("%d/%m/%Y"),
                )

    with overdue_col:
        st.subheader("⏰ Overdue loans")
        st.caption("Books requiring attention")

        if not statistics.overdue_loan_summaries:
            render_status_badge(
                "No overdue loans. Your library is up to date!",
                "success",
            )
        else:
            for loan in statistics.overdue_loan_summaries:
                render_loan_card(
                    book_title=loan.book_title,
                    reader_name=loan.reader_name,
                    start_date=loan.start_date.strftime("%d/%m/%Y"),
                    due_date=loan.due_date.strftime("%d/%m/%Y"),
                    overdue=True,
                )


def main() -> None:
    container = get_application_container()

    use_case = GetDashboardStatistics(
        unit_of_work_factory=container.unit_of_work_factory,
        clock=SystemClock(),
    )

    render_dashboard_page(use_case)


if __name__ == "__main__":
    main()
