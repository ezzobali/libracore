from unittest.mock import MagicMock

from libracore.presentation.streamlit.dependencies import ReaderUseCases
from libracore.presentation.streamlit.pages.readers import (
    render_readers_catalogue,
)


def test_readers_catalogue_lists_readers_when_search_is_empty(
    monkeypatch,
) -> None:
    use_cases = MagicMock(spec=ReaderUseCases)
    use_cases.list_readers.execute.return_value = []

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.text_input",
        MagicMock(return_value=""),
    )

    info_mock = MagicMock()
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.info",
        info_mock,
    )

    render_readers_catalogue(use_cases)

    use_cases.list_readers.execute.assert_called_once()
    use_cases.search_readers.execute.assert_not_called()
    info_mock.assert_called_once_with("No readers found.")


def test_readers_catalogue_searches_when_query_is_provided(
    monkeypatch,
) -> None:
    use_cases = MagicMock(spec=ReaderUseCases)

    alice = MagicMock()
    alice.first_name = "Alice"
    alice.last_name = "Dupont"
    alice.email.value = "alice@example.com"
    alice.id = "reader-123"
    alice.is_archived = False

    bob = MagicMock()
    bob.first_name = "Bob"
    bob.last_name = "Martin"
    bob.email.value = "bob@example.com"
    bob.id = "reader-456"
    bob.is_archived = False

    use_cases.list_readers.execute.return_value = [alice, bob]

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.text_input",
        MagicMock(return_value="Alice"),
    )

    subheader_mock = MagicMock()
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.subheader",
        subheader_mock,
    )

    render_readers_catalogue(use_cases)

    use_cases.list_readers.execute.assert_called_once_with()
    subheader_mock.assert_called_once_with("Alice Dupont")


def test_readers_catalogue_displays_reader_details(monkeypatch) -> None:
    use_cases = MagicMock(spec=ReaderUseCases)

    reader = MagicMock()
    reader.first_name = "Alice"
    reader.last_name = "Dupont"
    reader.email.value = "alice@example.com"
    reader.id = "reader-123"
    reader.is_archived = False

    use_cases.list_readers.execute.return_value = [reader]

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.text_input",
        MagicMock(return_value=""),
    )
    write_mock = MagicMock()
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.write",
        write_mock,
    )
    subheader_mock = MagicMock()
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.subheader",
        subheader_mock,
    )
    caption_mock = MagicMock()
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.caption",
        caption_mock,
    )
    success_mock = MagicMock()
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.success",
        success_mock,
    )

    render_readers_catalogue(use_cases)

    subheader_mock.assert_called_once_with("Alice Dupont")
    write_mock.assert_any_call("Email: alice@example.com")
    caption_mock.assert_called_once_with("ID: reader-123")
    success_mock.assert_called_once_with("Active")


def test_readers_catalogue_displays_archived_status(monkeypatch) -> None:
    use_cases = MagicMock(spec=ReaderUseCases)

    reader = MagicMock()
    reader.first_name = "Bob"
    reader.last_name = "Martin"
    reader.email.value = "bob@example.com"
    reader.id = "reader-456"
    reader.is_archived = True

    use_cases.list_readers.execute.return_value = [reader]

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.text_input",
        MagicMock(return_value=""),
    )
    warning_mock = MagicMock()
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.warning",
        warning_mock,
    )

    render_readers_catalogue(use_cases)

    warning_mock.assert_called_once_with("Archived")
