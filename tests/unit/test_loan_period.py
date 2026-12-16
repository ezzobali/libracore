from datetime import date, datetime

import pytest

from libracore.domain.value_objects.loan_period import LoanPeriod


def test_loan_period_accepts_valid_dates() -> None:
    period = LoanPeriod(
        start_date=date(2026, 1, 1),
        due_date=date(2026, 1, 15),
    )

    assert period.start_date == date(2026, 1, 1)
    assert period.due_date == date(2026, 1, 15)


def test_loan_period_calculates_duration() -> None:
    period = LoanPeriod(
        start_date=date(2026, 1, 1),
        due_date=date(2026, 1, 15),
    )

    assert period.duration_days == 14


@pytest.mark.parametrize(
    ("start_date", "due_date"),
    [
        (date(2026, 1, 1), date(2026, 1, 1)),
        (date(2026, 1, 15), date(2026, 1, 1)),
    ],
)
def test_loan_period_rejects_invalid_dates(
    start_date: date,
    due_date: date,
) -> None:
    with pytest.raises(ValueError):
        LoanPeriod(start_date=start_date, due_date=due_date)


def test_loan_period_is_immutable() -> None:
    period = LoanPeriod(
        start_date=date(2026, 1, 1),
        due_date=date(2026, 1, 15),
    )

    with pytest.raises(AttributeError):
        period.due_date = date(2026, 1, 20)  # type: ignore[misc]


def test_loan_period_rejects_datetime_values() -> None:
    with pytest.raises(TypeError):
        LoanPeriod(
            start_date=datetime(2026, 1, 1, 10, 30),
            due_date=date(2026, 1, 15),
        )

    with pytest.raises(TypeError):
        LoanPeriod(
            start_date=date(2026, 1, 1),
            due_date=datetime(2026, 1, 15, 10, 30),
        )
