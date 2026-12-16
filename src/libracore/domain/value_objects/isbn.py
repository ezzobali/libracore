import re
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ISBN:
    value: str

    def __post_init__(self) -> None:
        normalized = re.sub(r"[\s-]", "", self.value).upper()

        if len(normalized) == 10:
            if not self._is_valid_isbn_10(normalized):
                raise ValueError("Invalid ISBN-10 checksum.")
        elif len(normalized) == 13:
            if not self._is_valid_isbn_13(normalized):
                raise ValueError("Invalid ISBN-13 checksum.")
        else:
            raise ValueError("ISBN must contain 10 or 13 characters.")

        object.__setattr__(self, "value", normalized)

    @staticmethod
    def _is_valid_isbn_10(value: str) -> bool:
        if not re.fullmatch(r"\d{9}[\dX]", value):
            return False

        checksum = sum(
            (10 - index) * (10 if char == "X" else int(char))
            for index, char in enumerate(value)
        )
        return checksum % 11 == 0

    @staticmethod
    def _is_valid_isbn_13(value: str) -> bool:
        if not value.isdigit():
            return False

        checksum = sum(
            int(char) * (1 if index % 2 == 0 else 3)
            for index, char in enumerate(value[:12])
        )
        expected_check_digit = (10 - checksum % 10) % 10

        return expected_check_digit == int(value[-1])
