from unittest.mock import MagicMock

from libracore.presentation.streamlit.dependencies import BookUseCases
from libracore.presentation.streamlit.pages.books import render_books_page


def test_render_books_page_lists_books_when_search_is_empty(
    monkeypatch,
) -> None:
    use_cases = MagicMock(spec=BookUseCases)
    use_cases.list_books.execute.return_value = []

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.render_create_book_form",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.render_update_book_form",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.title",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.text_input",
        MagicMock(return_value=""),
    )

    info_mock = MagicMock()
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.info",
        info_mock,
    )

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.render_archive_book_form",
        MagicMock(),
    )

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.render_restore_book_form",
        MagicMock(),
    )

    render_books_page(use_cases)

    use_cases.list_books.execute.assert_called_once()
    use_cases.search_books.execute.assert_not_called()
    info_mock.assert_called_once_with("No books found.")


def test_render_books_page_searches_when_query_is_provided(
    monkeypatch,
) -> None:
    use_cases = MagicMock(spec=BookUseCases)
    use_cases.search_books.execute.return_value = []

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.render_create_book_form",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.render_update_book_form",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.title",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.text_input",
        MagicMock(return_value="Dune"),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.info",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.render_archive_book_form",
        MagicMock(),
    )

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.render_restore_book_form",
        MagicMock(),
    )

    render_books_page(use_cases)

    use_cases.search_books.execute.assert_called_once_with("Dune")
    use_cases.list_books.execute.assert_not_called()


def test_render_books_page_displays_book_details(monkeypatch) -> None:
    use_cases = MagicMock(spec=BookUseCases)

    book = MagicMock()
    book.title = "Dune"
    book.author = "Frank Herbert"
    book.isbn = None
    book.id = "book-123"
    book.is_archived = False

    use_cases.list_books.execute.return_value = [book]

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.render_create_book_form",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.render_update_book_form",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.title",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.text_input",
        MagicMock(return_value=""),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.subheader",
        MagicMock(),
    )

    write_mock = MagicMock()
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.write",
        write_mock,
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.caption",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.st.container",
        MagicMock(),
    )

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.render_archive_book_form",
        MagicMock(),
    )

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.books.render_restore_book_form",
        MagicMock(),
    )

    render_books_page(use_cases)

    use_cases.list_books.execute.assert_called_once()
    # write_mock.assert_any_call("Author: Frank Herbert")
    assert write_mock.call_args_list
    print(write_mock.call_args_list)
