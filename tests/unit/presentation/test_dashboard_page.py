from unittest.mock import Mock

from libracore.application.dto.dashboard_statistics import DashboardStatistics
from libracore.presentation.streamlit.pages.dashboard import (
    render_dashboard_page,
)


def create_mock_column(metrics: list[tuple[str, int]]) -> Mock:
    column = Mock()
    column.__enter__ = Mock(return_value=column)
    column.__exit__ = Mock(return_value=None)
    column.metric.side_effect = lambda label, value: metrics.append((label, value))
    return column


def test_dashboard_page_displays_statistics(monkeypatch) -> None:
    statistics = DashboardStatistics(
        total_books=100,
        active_readers=50,
        active_loans=20,
        overdue_loans=3,
        available_books=80,
        recent_loans=[],
        overdue_loan_summaries=[],
    )

    use_case = Mock()
    use_case.execute.return_value = statistics

    metrics: list[tuple[str, int]] = []

    monkeypatch.setattr("streamlit.title", Mock())
    monkeypatch.setattr("streamlit.caption", Mock())
    monkeypatch.setattr("streamlit.subheader", Mock())
    monkeypatch.setattr("streamlit.divider", Mock())
    monkeypatch.setattr("streamlit.info", Mock())
    monkeypatch.setattr("streamlit.success", Mock())

    def mock_columns(count: int) -> list[Mock]:
        return [create_mock_column(metrics) for _ in range(count)]

    monkeypatch.setattr("streamlit.columns", mock_columns)

    render_dashboard_page(use_case)

    assert len(metrics) == 5
    assert ("Total books", 100) in metrics
    assert ("Active readers", 50) in metrics
    assert ("Active loans", 20) in metrics
    assert ("Overdue loans", 3) in metrics
    assert ("Available books", 80) in metrics

    use_case.execute.assert_called_once()
