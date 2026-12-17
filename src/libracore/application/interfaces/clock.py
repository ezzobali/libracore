from datetime import date
from typing import Protocol


class Clock(Protocol):
    """Contract for providing the current date."""

    def today(self) -> date:
        """Return the current date."""
