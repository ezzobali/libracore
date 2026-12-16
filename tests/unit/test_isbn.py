import pytest

from libracore.domain.value_objects.isbn import ISBN


@pytest.mark.parametrize(
    "value",
    [
        "0306406152",
        "9780306406157",
        "0-306-40615-2",
        "978-0-306-40615-7",
    ],
)
def test_isbn_accepts_valid_values(value: str) -> None:
    isbn = ISBN(value)

    assert isbn.value in {"0306406152", "9780306406157"}


@pytest.mark.parametrize(
    "value",
    [
        "",
        "123",
        "1234567890",
        "9781234567890",
        "ABCDEFGHIJ",
        "9780306406158",
    ],
)
def test_isbn_rejects_invalid_values(value: str) -> None:
    with pytest.raises(ValueError):
        ISBN(value)


def test_isbn_normalizes_hyphens_and_whitespace() -> None:
    isbn = ISBN(" 978-0-306-40615-7 ")

    assert isbn.value == "9780306406157"
