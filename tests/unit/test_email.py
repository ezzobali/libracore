import pytest

from libracore.domain.value_objects.email import Email


@pytest.mark.parametrize(
    "value",
    [
        "user@example.com",
        "first.last@example.com",
        "user+tag@example.co.uk",
    ],
)
def test_email_accepts_valid_addresses(value: str) -> None:
    email = Email(value)

    assert email.value == value


@pytest.mark.parametrize(
    "value",
    [
        "",
        "   ",
        "user",
        "@example.com",
        "user@",
        "user@@example.com",
        "user name@example.com",
        "user@example",
    ],
)
def test_email_rejects_invalid_addresses(value: str) -> None:
    with pytest.raises(ValueError):
        Email(value)


def test_email_strips_surrounding_whitespace() -> None:
    email = Email(" user@example.com ")

    assert email.value == "user@example.com"


def test_email_normalizes_case() -> None:
    email = Email("USER@EXAMPLE.COM")

    assert email.value == "user@example.com"


def test_email_is_immutable() -> None:
    email = Email("user@example.com")

    with pytest.raises(AttributeError):
        email.value = "other@example.com"  # type: ignore[misc]
