from unittest.mock import MagicMock
from uuid import uuid4

from libracore.presentation.streamlit.dependencies import ReaderUseCases
from libracore.presentation.streamlit.pages.readers import (
    render_archive_reader_form,
)


def test_archive_reader_form_archives_selected_reader(monkeypatch) -> None:
    use_cases = MagicMock(spec=ReaderUseCases)

    reader = MagicMock()
    reader.id = uuid4()
    reader.first_name = "Alice"
    reader.last_name = "Dupont"
    reader.email.value = "alice@example.com"
    reader.is_archived = False

    use_cases.list_readers.execute.return_value = [reader]

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.selectbox",
        MagicMock(return_value="Alice Dupont (alice@example.com)"),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.checkbox",
        MagicMock(return_value=True),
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

    render_archive_reader_form(use_cases)

    use_cases.archive_reader.execute.assert_called_once_with(reader.id)
