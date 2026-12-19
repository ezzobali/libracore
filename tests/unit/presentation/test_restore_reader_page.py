from unittest.mock import MagicMock
from uuid import uuid4

from libracore.presentation.streamlit.dependencies import ReaderUseCases
from libracore.presentation.streamlit.pages.readers import (
    render_restore_reader_form,
)


def test_restore_reader_form_restores_selected_reader(monkeypatch) -> None:
    use_cases = MagicMock(spec=ReaderUseCases)

    reader = MagicMock()
    reader.id = uuid4()
    reader.first_name = "Alice"
    reader.last_name = "Dupont"
    reader.email.value = "alice@example.com"
    reader.is_archived = True

    use_cases.list_readers.execute.return_value = [reader]

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.selectbox",
        MagicMock(return_value="Alice Dupont (alice@example.com)"),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.button",
        MagicMock(return_value=True),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.success",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.rerun",
        MagicMock(),
    )

    render_restore_reader_form(use_cases)

    use_cases.restore_reader.execute.assert_called_once_with(reader.id)


def test_restore_reader_form_displays_message_when_no_archived_readers(
    monkeypatch,
) -> None:
    use_cases = MagicMock(spec=ReaderUseCases)
    use_cases.list_readers.execute.return_value = []

    info_mock = MagicMock()
    button_mock = MagicMock()

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.info",
        info_mock,
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.button",
        button_mock,
    )

    render_restore_reader_form(use_cases)

    info_mock.assert_called_once_with("No archived readers available to restore.")
    button_mock.assert_not_called()
    use_cases.restore_reader.execute.assert_not_called()


def test_restore_reader_form_displays_validation_error(monkeypatch) -> None:
    use_cases = MagicMock(spec=ReaderUseCases)

    reader = MagicMock()
    reader.id = uuid4()
    reader.first_name = "Alice"
    reader.last_name = "Dupont"
    reader.email.value = "alice@example.com"
    reader.is_archived = True

    use_cases.list_readers.execute.return_value = [reader]
    use_cases.restore_reader.execute.side_effect = ValueError(
        "Reader cannot be restored."
    )

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.selectbox",
        MagicMock(return_value="Alice Dupont (alice@example.com)"),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.button",
        MagicMock(return_value=True),
    )

    error_mock = MagicMock()
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.error",
        error_mock,
    )

    render_restore_reader_form(use_cases)

    error_mock.assert_called_once_with("Reader cannot be restored.")
    use_cases.restore_reader.execute.assert_called_once_with(reader.id)
