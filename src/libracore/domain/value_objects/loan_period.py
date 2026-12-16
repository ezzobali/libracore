from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True, slots=True)
class LoanPeriod:
    start_date: date
    due_date: date

    def __post_init__(self) -> None:
        if isinstance(self.start_date, datetime) or not isinstance(
            self.start_date, date
        ):
            raise TypeError("Start date must be a date, not a datetime.")

        if isinstance(self.due_date, datetime) or not isinstance(self.due_date, date):
            raise TypeError("Due date must be a date, not a datetime.")

        if self.due_date <= self.start_date:
            raise ValueError("Due date must be after start date.")

    @property
    def duration_days(self) -> int:
        return (self.due_date - self.start_date).days
