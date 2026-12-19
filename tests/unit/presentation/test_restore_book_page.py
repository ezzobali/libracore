from unittest.mock import MagicMock
from uuid import uuid4

from libracore.presentation.streamlit.dependencies import BookUseCases
from libracore.presentation.streamlit.pages.books import render_restore_book_form


def test_restore_book_form_calls_restore_use_case(monkeypatch) -> None:
    use_cases = MagicMock(spec=BookUseCases)

    book_id = uuid4()
    book = MagicMock()
    book.id = book_id
    book.title = "Dune"
    book.author = "Frank Herbert"

    use_cases.list_books.execute.return_value = [book]

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.selectbox",
        MagicMock(return_value=book_id),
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
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.rerun",
        MagicMock(),
    )

    render_restore_book_form(use_cases)

    use_cases.restore_book.execute.assert_called_once_with(book_id)


def test_restore_book_form_displays_message_when_no_archived_books(
    monkeypatch,
) -> None:
    use_cases = MagicMock(spec=BookUseCases)

    active_book = MagicMock()
    active_book.is_archived = False

    use_cases.list_books.execute.return_value = [active_book]

    info_mock = MagicMock()

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.subheader",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.info",
        info_mock,
    )

    render_restore_book_form(use_cases)

    info_mock.assert_called_once_with("No archived books available to restore.")
    use_cases.restore_book.execute.assert_not_called()


def test_restore_book_form_displays_error_when_restore_fails(
    monkeypatch,
) -> None:
    use_cases = MagicMock(spec=BookUseCases)

    book_id = uuid4()
    book = MagicMock()
    book.id = book_id
    book.title = "Dune"
    book.author = "Frank Herbert"
    book.is_archived = True

    use_cases.list_books.execute.return_value = [book]
    use_cases.restore_book.execute.side_effect = ValueError("Book cannot be restored.")

    error_mock = MagicMock()
    rerun_mock = MagicMock()

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.selectbox",
        MagicMock(return_value=book_id),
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
        error_mock,
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.rerun",
        rerun_mock,
    )

    render_restore_book_form(use_cases)

    error_mock.assert_called_once_with("Book cannot be restored.")
    rerun_mock.assert_not_called()
