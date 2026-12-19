from unittest.mock import MagicMock

from libracore.presentation.streamlit.dependencies import BookUseCases
from libracore.presentation.streamlit.pages.books import render_create_book_form


def test_create_book_form_calls_create_use_case(monkeypatch) -> None:
    use_cases = MagicMock(spec=BookUseCases)

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.text_input",
        MagicMock(side_effect=["Dune", "Frank Herbert", "9780441172719"]),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.form",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.form_submit_button",
        MagicMock(return_value=True),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.success",
        MagicMock(),
    )

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.subheader",
        MagicMock(),
    )

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.error",
        MagicMock(),
    )

    render_create_book_form(use_cases)

    use_cases.create_book.execute.assert_called_once()


def test_create_book_form_accepts_empty_isbn(monkeypatch) -> None:
    use_cases = MagicMock(spec=BookUseCases)

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.text_input",
        MagicMock(side_effect=["Dune", "Frank Herbert", ""]),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.form",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.form_submit_button",
        MagicMock(return_value=True),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.subheader",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.success",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.error",
        MagicMock(),
    )

    render_create_book_form(use_cases)

    use_cases.create_book.execute.assert_called_once_with(
        title="Dune",
        author="Frank Herbert",
        isbn=None,
    )


def test_create_book_form_displays_validation_error(monkeypatch) -> None:
    use_cases = MagicMock(spec=BookUseCases)
    use_cases.create_book.execute.side_effect = ValueError("Invalid ISBN")

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.text_input",
        MagicMock(side_effect=["Dune", "Frank Herbert", "INVALID"]),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.form",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.form_submit_button",
        MagicMock(return_value=True),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.subheader",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.success",
        MagicMock(),
    )
    error_mock = MagicMock()
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.error",
        error_mock,
    )

    render_create_book_form(use_cases)

    error_mock.assert_called_once_with("ISBN must contain 10 or 13 characters.")

    use_cases.create_book.execute.assert_not_called()


def test_create_book_form_reruns_page_after_success(monkeypatch) -> None:
    use_cases = MagicMock(spec=BookUseCases)

    book = MagicMock()
    book.title = "Dune"
    use_cases.create_book.execute.return_value = book

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.text_input",
        MagicMock(side_effect=["Dune", "Frank Herbert", ""]),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.form",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.form_submit_button",
        MagicMock(return_value=True),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.subheader",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.success",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.error",
        MagicMock(),
    )
    rerun_mock = MagicMock()
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.rerun",
        rerun_mock,
    )

    render_create_book_form(use_cases)

    rerun_mock.assert_called_once()
