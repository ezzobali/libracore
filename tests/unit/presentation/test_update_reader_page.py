from unittest.mock import MagicMock
from uuid import uuid4

from libracore.presentation.streamlit.dependencies import ReaderUseCases
from libracore.presentation.streamlit.pages.readers import (
    render_update_reader_form,
)


def test_update_reader_form_submits_valid_data(monkeypatch) -> None:
    use_cases = MagicMock(spec=ReaderUseCases)

    reader_id = uuid4()
    reader = MagicMock()
    reader.id = reader_id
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
        "libracore.presentation.streamlit.pages.readers.st.text_input",
        MagicMock(
            side_effect=[
                "Alice Updated",
                "Dupont",
                "alice.updated@example.com",
            ]
        ),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.form",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.form_submit_button",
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

    render_update_reader_form(use_cases)

    use_cases.update_reader.execute.assert_called_once_with(
        reader_id=reader_id,
        first_name="Alice Updated",
        last_name="Dupont",
        email="alice.updated@example.com",
    )


def test_update_reader_form_displays_validation_error(monkeypatch) -> None:
    use_cases = MagicMock(spec=ReaderUseCases)

    reader = MagicMock()
    reader.id = uuid4()
    reader.first_name = "Alice"
    reader.last_name = "Dupont"
    reader.email.value = "alice@example.com"
    reader.is_archived = False

    use_cases.list_readers.execute.return_value = [reader]
    use_cases.update_reader.execute.side_effect = ValueError("Invalid email address.")

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.selectbox",
        MagicMock(return_value="Alice Dupont (alice@example.com)"),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.text_input",
        MagicMock(side_effect=["Alice", "Dupont", "invalid-email"]),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.form",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.form_submit_button",
        MagicMock(return_value=True),
    )

    error_mock = MagicMock()
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.error",
        error_mock,
    )

    render_update_reader_form(use_cases)

    error_mock.assert_called_once_with("Invalid email address.")
