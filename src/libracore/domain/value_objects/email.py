from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Email:
    value: str

    def __post_init__(self) -> None:
        normalized_value = self.value.strip().lower()

        if not normalized_value:
            raise ValueError("Email address cannot be empty.")

        if normalized_value.count("@") != 1:
            raise ValueError("Email address must contain exactly one '@'.")

        local_part, domain = normalized_value.split("@")

        if not local_part or not domain:
            raise ValueError("Email address must contain a local part and a domain.")

        if any(char.isspace() for char in normalized_value):
            raise ValueError("Email address cannot contain whitespace.")

        if "." not in domain:
            raise ValueError("Email domain must contain an extension.")

        if domain.startswith(".") or domain.endswith("."):
            raise ValueError("Email domain cannot start or end with a dot.")

        if ".." in domain:
            raise ValueError("Email domain cannot contain consecutive dots.")

        object.__setattr__(self, "value", normalized_value)

    def __str__(self) -> str:
        return self.value
