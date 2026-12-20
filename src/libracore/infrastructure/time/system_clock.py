"""System clock implementation."""

from datetime import date

from libracore.application.interfaces.clock import Clock


class SystemClock(Clock):
    """Provide the current system date."""

    def today(self) -> date:
        """Return today's date."""
        return date.today()
