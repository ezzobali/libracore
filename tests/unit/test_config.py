import pytest

from libracore.config import Settings


def test_settings_uses_default_database_url() -> None:
    settings = Settings.from_environment()

    assert settings.database_url == "sqlite:///libracore.db"


def test_settings_reads_database_url_from_environment(
    monkeypatch,
) -> None:
    monkeypatch.setenv(
        "LIBRACORE_DATABASE_URL",
        "sqlite:///test.db",
    )

    settings = Settings.from_environment()

    assert settings.database_url == "sqlite:///test.db"


def test_settings_are_immutable() -> None:
    settings = Settings()

    with pytest.raises(AttributeError):
        settings.database_url = "sqlite:///changed.db"  # type: ignore[misc]
