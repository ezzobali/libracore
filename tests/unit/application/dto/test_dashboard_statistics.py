from libracore.application.dto.dashboard_statistics import DashboardStatistics


def test_dashboard_statistics_stores_all_metrics() -> None:
    statistics = DashboardStatistics(
        total_books=100,
        active_readers=45,
        active_loans=20,
        overdue_loans=3,
        available_books=80,
        recent_loans=[],
        overdue_loan_summaries=[],
    )

    assert statistics.total_books == 100
    assert statistics.active_readers == 45
    assert statistics.active_loans == 20
    assert statistics.overdue_loans == 3
    assert statistics.available_books == 80
    assert statistics.recent_loans == []
    assert statistics.overdue_loan_summaries == []


def test_dashboard_statistics_is_immutable() -> None:
    statistics = DashboardStatistics(
        total_books=100,
        active_readers=45,
        active_loans=20,
        overdue_loans=3,
        available_books=80,
        recent_loans=[],
        overdue_loan_summaries=[],
    )

    try:
        statistics.total_books = 200
    except AttributeError:
        pass
    else:
        raise AssertionError("DashboardStatistics should be immutable.")
