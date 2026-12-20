"""Readers management page."""

import streamlit as st

from libracore.presentation.streamlit.container import (
    get_application_container,
)
from libracore.presentation.streamlit.dependencies import (
    ReaderUseCases,
    create_reader_use_cases,
)


def render_readers_catalogue(use_cases: ReaderUseCases) -> None:
    """Display the searchable readers catalogue."""

    search_query = st.text_input(
        "Search readers",
        placeholder="Enter a name or email...",
        key="readers_search",
    )

    readers = use_cases.list_readers.execute()

    if search_query.strip():
        query = search_query.strip().casefold()
        readers = [
            reader
            for reader in readers
            if query in reader.first_name.casefold()
            or query in reader.last_name.casefold()
            or query in reader.email.value.casefold()
        ]

    if not readers:
        st.info("No readers found.")
        return

    for reader in readers:
        with st.container(border=True):
            st.subheader(f"{reader.first_name} {reader.last_name}")
            st.write(f"Email: {reader.email.value}")

            if reader.is_archived:
                st.warning("Archived")
            else:
                st.success("Active")

            st.caption(f"ID: {reader.id}")


def render_create_reader_form(use_cases: ReaderUseCases) -> None:
    """Display the reader creation form."""

    st.subheader("Add a new reader")
    st.caption("Register a new member in your library.")

    with st.container(border=True), st.form("create_reader_form"):
        first_name = st.text_input(
            "First name",
            placeholder="Enter first name",
        )
        last_name = st.text_input(
            "Last name",
            placeholder="Enter last name",
        )
        email = st.text_input(
            "Email address",
            placeholder="reader@example.com",
        )

        submitted = st.form_submit_button(
            "Create reader",
            use_container_width=True,
        )

    if submitted:
        try:
            use_cases.create_reader.execute(
                first_name=first_name,
                last_name=last_name,
                email=email,
            )

            st.session_state["success_message"] = (
                f"Reader '{first_name} {last_name}' created successfully."
            )
            st.rerun()

        except ValueError as error:
            st.error(str(error))


def render_update_reader_form(use_cases: ReaderUseCases) -> None:
    """Display the reader update form."""

    st.subheader("Edit a reader")
    st.caption("Update the information of an active reader.")

    readers = [
        reader for reader in use_cases.list_readers.execute() if not reader.is_archived
    ]

    if not readers:
        st.info("No active readers available.")
        return

    reader_options = {
        (f"{reader.first_name} {reader.last_name} ({reader.email.value})"): reader.id
        for reader in readers
    }

    selected_label = st.selectbox(
        "Select a reader",
        options=list(reader_options.keys()),
    )
    selected_reader_id = reader_options[selected_label]

    selected_reader = next(
        reader for reader in readers if reader.id == selected_reader_id
    )

    with st.container(border=True), st.form("update_reader_form"):
        first_name = st.text_input(
            "First name",
            value=selected_reader.first_name,
        )
        last_name = st.text_input(
            "Last name",
            value=selected_reader.last_name,
        )
        email = st.text_input(
            "Email address",
            value=selected_reader.email.value,
        )

        submitted = st.form_submit_button(
            "Update reader",
            use_container_width=True,
        )

    if submitted:
        try:
            use_cases.update_reader.execute(
                reader_id=selected_reader_id,
                first_name=first_name,
                last_name=last_name,
                email=email,
            )

            st.session_state["success_message"] = (
                f"Reader '{first_name} {last_name}' updated successfully."
            )
            st.rerun()

        except ValueError as error:
            st.error(str(error))


def render_archive_reader_form(use_cases: ReaderUseCases) -> None:
    """Display the reader archival form."""

    st.subheader("Archive a reader")
    st.caption("Deactivate a reader without deleting their history.")

    readers = [
        reader for reader in use_cases.list_readers.execute() if not reader.is_archived
    ]

    if not readers:
        st.info("No active readers available to archive.")
        return

    reader_options = {
        (f"{reader.first_name} {reader.last_name} ({reader.email.value})"): reader.id
        for reader in readers
    }

    selected_label = st.selectbox(
        "Select a reader to archive",
        options=list(reader_options.keys()),
        key="archive_reader_select",
    )
    selected_reader_id = reader_options[selected_label]

    with st.container(border=True):
        st.markdown(
            '<div class="lc-status lc-status--warning">'
            "Archiving a reader prevents them from borrowing books."
            "</div>",
            unsafe_allow_html=True,
        )

        confirmed = st.checkbox(
            "I confirm that I want to archive this reader.",
            key="confirm_archive_reader",
        )

        if st.button(
            "Archive reader",
            disabled=not confirmed,
            use_container_width=True,
        ):
            try:
                use_cases.archive_reader.execute(selected_reader_id)

                st.session_state["success_message"] = "Reader archived successfully."
                st.rerun()

            except ValueError as error:
                st.error(str(error))


def render_restore_reader_form(use_cases: ReaderUseCases) -> None:
    """Display the reader restoration form."""

    st.subheader("Restore a reader")
    st.caption("Reactivate an archived library member.")

    readers = [
        reader for reader in use_cases.list_readers.execute() if reader.is_archived
    ]

    if not readers:
        st.info("No archived readers available to restore.")
        return

    reader_options = {
        (f"{reader.first_name} {reader.last_name} ({reader.email.value})"): reader.id
        for reader in readers
    }

    selected_label = st.selectbox(
        "Select a reader to restore",
        options=list(reader_options.keys()),
        key="restore_reader_select",
    )
    selected_reader_id = reader_options[selected_label]

    with st.container(border=True):
        st.write("The selected reader will become active again.")

        if st.button(
            "Restore reader",
            use_container_width=True,
        ):
            try:
                use_cases.restore_reader.execute(selected_reader_id)

                st.session_state["success_message"] = "Reader restored successfully."
                st.rerun()

            except ValueError as error:
                st.error(str(error))


def render_readers_page(use_cases: ReaderUseCases) -> None:
    """Display the readers management page."""

    st.title("Readers Management")
    st.caption("Manage library members, contact information and reader records.")

    if "success_message" in st.session_state:
        st.success(st.session_state.pop("success_message"))

    st.divider()

    catalogue_tab, create_tab, update_tab, admin_tab = st.tabs(
        [
            "👥 Directory",
            "➕ Add a reader",
            "✏️ Edit a reader",
            "⚙️ Administration",
        ]
    )

    with catalogue_tab:
        render_readers_catalogue(use_cases)

    with create_tab:
        render_create_reader_form(use_cases)

    with update_tab:
        render_update_reader_form(use_cases)

    with admin_tab:
        st.subheader("Reader administration")
        st.caption("Archive or restore library members.")

        archive_tab, restore_tab = st.tabs(["Archive", "Restore"])

        with archive_tab:
            render_archive_reader_form(use_cases)

        with restore_tab:
            render_restore_reader_form(use_cases)


def main() -> None:
    """Initialize and render the readers page."""

    container = get_application_container()
    use_cases = create_reader_use_cases(container)

    render_readers_page(use_cases)


if __name__ == "__main__":
    main()
