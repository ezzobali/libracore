"""Books catalogue page."""

import streamlit as st

from libracore.application.exceptions.book_not_found_error import (
    BookNotFoundError,
)
from libracore.domain.value_objects.isbn import ISBN
from libracore.presentation.streamlit.container import (
    get_application_container,
)
from libracore.presentation.streamlit.dependencies import (
    BookUseCases,
    create_book_use_cases,
)


def render_books_page(use_cases: BookUseCases) -> None:
    """Render the books management page."""

    st.title("📚 Books Management")
    st.caption("Manage your library catalogue and book records.")

    if "success_message" in st.session_state:
        st.success(st.session_state.pop("success_message"))

    st.divider()

    catalogue_tab, create_tab, update_tab, administration_tab = st.tabs(
        [
            "📖 Catalogue",
            "➕ Add a book",
            "✏️ Edit a book",
            "⚙️ Administration",
        ]
    )

    with catalogue_tab:
        render_books_catalogue(use_cases)

    with create_tab:
        render_create_book_form(use_cases)

    with update_tab:
        render_update_book_form(use_cases)

    with administration_tab:
        st.subheader("Book administration")
        st.caption("Manage archived books and catalogue records.")

        render_archive_book_form(use_cases)

        st.divider()

        render_restore_book_form(use_cases)


def render_books_catalogue(use_cases: BookUseCases) -> None:
    """Render the searchable books catalogue."""

    st.subheader("Library catalogue")
    st.caption("Browse and search all registered books.")

    search_query = st.text_input(
        "Search books",
        placeholder="Enter a title or author...",
        key="books_search",
    )

    try:
        if search_query.strip():
            books = use_cases.search_books.execute(search_query)
        else:
            books = use_cases.list_books.execute()

    except ValueError as error:
        st.error(str(error))
        return

    if not books:
        st.info("No books found.")
        return

    st.caption(f"{len(books)} book(s) found")

    for book in books:
        with st.container(border=True):
            st.subheader(book.title)
            st.write(f"**Author:** {book.author}")

            if book.isbn:
                st.caption(f"ISBN: {book.isbn.value}")

            if book.is_archived:
                st.warning("Archived")
            else:
                st.markdown(
                    (
                        '<div class="lc-status lc-status--success">'
                        "Active in catalogue"
                        "</div>"
                    ),
                    unsafe_allow_html=True,
                )

            with st.expander("Book details"):
                st.caption(f"Book ID: {book.id}")


def render_create_book_form(use_cases: BookUseCases) -> None:
    """Render the form used to create a book."""

    st.subheader("Add a new book")
    st.caption("Register a new book in your library catalogue.")

    with st.container(border=True), st.form("create_book_form"):
        title = st.text_input(
            "Title",
            placeholder="Enter the book title",
        )
        author = st.text_input(
            "Author",
            placeholder="Enter the author's name",
        )
        isbn_value = st.text_input(
            "ISBN (optional)",
            placeholder="Enter the ISBN",
        )

        submitted = st.form_submit_button(
            "Create book",
            use_container_width=True,
        )

    if submitted:
        try:
            isbn = ISBN(isbn_value) if isbn_value.strip() else None

            book = use_cases.create_book.execute(
                title=title,
                author=author,
                isbn=isbn,
            )

            st.session_state["success_message"] = (
                f"Book '{book.title}' created successfully."
            )
            st.rerun()

        except ValueError as error:
            st.error(str(error))


def render_update_book_form(use_cases: BookUseCases) -> None:
    """Render the form used to update an existing book."""

    st.subheader("Update a book")
    st.caption("Select a book and update its information.")

    books = use_cases.list_books.execute()

    if not books:
        st.info("No books available to update.")
        return

    books_by_id = {book.id: book for book in books}

    selected_book_id = st.selectbox(
        "Select a book",
        options=list(books_by_id.keys()),
        format_func=lambda book_id: (
            f"{books_by_id[book_id].title} — {books_by_id[book_id].author}"
        ),
    )

    selected_book = books_by_id[selected_book_id]

    with st.container(border=True), st.form("update_book_form"):
        title = st.text_input(
            "Title",
            value=selected_book.title,
        )
        author = st.text_input(
            "Author",
            value=selected_book.author,
        )

        submitted = st.form_submit_button(
            "Update book",
            use_container_width=True,
        )

    if submitted:
        try:
            book = use_cases.update_book.execute(
                book_id=selected_book.id,
                title=title,
                author=author,
            )

            st.session_state["success_message"] = (
                f"Book '{book.title}' updated successfully."
            )
            st.rerun()

        except (ValueError, BookNotFoundError) as error:
            st.error(str(error))


def render_archive_book_form(use_cases: BookUseCases) -> None:
    """Render the form used to archive a book."""

    st.subheader("Archive a book")
    st.caption("Remove a book from the active catalogue.")

    books = [book for book in use_cases.list_books.execute() if not book.is_archived]

    if not books:
        st.info("No books available to archive.")
        return

    books_by_id = {book.id: book for book in books}

    selected_book_id = st.selectbox(
        "Select a book to archive",
        options=list(books_by_id.keys()),
        format_func=lambda book_id: (
            f"{books_by_id[book_id].title} — {books_by_id[book_id].author}"
        ),
        key="archive_book_select",
    )

    selected_book = books_by_id[selected_book_id]

    with st.container(border=True), st.form("archive_book_form"):
        st.markdown(
            f'<div class="lc-status lc-status--warning">'
            f"You are about to archive '{selected_book.title}'."
            f"</div>",
            unsafe_allow_html=True,
        )
        submitted = st.form_submit_button(
            "Archive book",
            use_container_width=True,
        )

    if submitted:
        try:
            use_cases.archive_book.execute(selected_book.id)

            st.session_state["success_message"] = (
                f"Book '{selected_book.title}' archived successfully."
            )
            st.rerun()

        except (ValueError, BookNotFoundError) as error:
            st.error(str(error))


def render_restore_book_form(use_cases: BookUseCases) -> None:
    """Render the form used to restore an archived book."""

    st.subheader("Restore an archived book")
    st.caption("Return an archived book to the active catalogue.")

    books = use_cases.list_books.execute()

    archived_books = [book for book in books if book.is_archived]

    if not archived_books:
        st.info("No archived books available to restore.")
        return

    books_by_id = {book.id: book for book in archived_books}

    selected_book_id = st.selectbox(
        "Select an archived book",
        options=list(books_by_id.keys()),
        format_func=lambda book_id: (
            f"{books_by_id[book_id].title} — {books_by_id[book_id].author}"
        ),
        key="restore_book_select",
    )

    selected_book = books_by_id[selected_book_id]

    with st.container(border=True), st.form("restore_book_form"):
        st.write(f"Restore **{selected_book.title}**?")
        submitted = st.form_submit_button(
            "Restore book",
            use_container_width=True,
        )

    if submitted:
        try:
            use_cases.restore_book.execute(selected_book.id)

            st.session_state["success_message"] = (
                f"Book '{selected_book.title}' restored successfully."
            )
            st.rerun()

        except (ValueError, BookNotFoundError) as error:
            st.error(str(error))


def main() -> None:
    """Initialize and render the books page."""

    container = get_application_container()
    use_cases = create_book_use_cases(container)

    render_books_page(use_cases)


if __name__ == "__main__":
    main()
