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

    st.write(f"**{len(readers)} reader(s) found**")

    for reader in readers:
        with st.container(border=True):
            st.subheader(f"{reader.first_name} {reader.last_name}")
            st.write(f"Email: {reader.email.value}")
            st.caption(f"ID: {reader.id}")

            if reader.is_archived:
                st.warning("Archived")
            else:
                st.success("Active")


def render_create_reader_form(use_cases: ReaderUseCases) -> None:
    """Display the reader creation form."""
    st.subheader("Add a new reader")

    with st.form("create_reader_form"):
        first_name = st.text_input("First name")
        last_name = st.text_input("Last name")
        email = st.text_input("Email address")

        submitted = st.form_submit_button("Create reader")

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

    readers = [
        reader for reader in use_cases.list_readers.execute() if not reader.is_archived
    ]

    if not readers:
        st.info("No active readers available.")
        return

    reader_options = {
        f"{reader.first_name} {reader.last_name} ({reader.email.value})": reader.id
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

    with st.form("update_reader_form"):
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

        submitted = st.form_submit_button("Update reader")

    if submitted:
        try:
            use_cases.update_reader.execute(
                reader_id=selected_reader_id,
                first_name=first_name,
                last_name=last_name,
                email=email,
            )
            st.session_state["success_message"] = (
                f"Reader '{first_name} {last_name}' Reader updated successfully."
            )
            st.rerun()

        except ValueError as error:
            st.error(str(error))


def render_archive_reader_form(use_cases: ReaderUseCases) -> None:
    """Display the reader archival form."""
    st.subheader("Archive a reader")

    readers = [
        reader for reader in use_cases.list_readers.execute() if not reader.is_archived
    ]

    if not readers:
        st.info("No active readers available to archive.")
        return

    reader_options = {
        f"{reader.first_name} {reader.last_name} ({reader.email.value})": reader.id
        for reader in readers
    }

    selected_label = st.selectbox(
        "Select a reader to archive",
        options=list(reader_options.keys()),
    )
    selected_reader_id = reader_options[selected_label]

    confirmed = st.checkbox("I confirm that I want to archive this reader.")

    if st.button("Archive reader", disabled=not confirmed):
        try:
            use_cases.archive_reader.execute(selected_reader_id)
            st.session_state["success_message"] = "Reader archived successfully."
            st.rerun()

        except ValueError as error:
            st.error(str(error))


def render_restore_reader_form(use_cases: ReaderUseCases) -> None:
    """Display the reader restoration form."""
    st.subheader("Restore a reader")

    readers = [
        reader for reader in use_cases.list_readers.execute() if reader.is_archived
    ]

    if not readers:
        st.info("No archived readers available to restore.")
        return

    reader_options = {
        f"{reader.first_name} {reader.last_name} ({reader.email.value})": reader.id
        for reader in readers
    }

    selected_label = st.selectbox(
        "Select a reader to restore",
        options=list(reader_options.keys()),
    )
    selected_reader_id = reader_options[selected_label]

    if st.button("Restore reader"):
        try:
            use_cases.restore_reader.execute(selected_reader_id)
            st.session_state["success_message"] = "Reader restored successfully."
            st.rerun()
        except ValueError as error:
            st.error(str(error))


def render_readers_page(use_cases: ReaderUseCases) -> None:
    """Display the readers management page."""
    st.title("Readers Management")
    st.caption("Manage library readers.")

    if "success_message" in st.session_state:
        st.success(st.session_state.pop("success_message"))

    catalogue_tab, create_tab, update_tab, admin_tab = st.tabs(
        ["Catalogue", "Add a reader", "Edit a reader", "Administration"]
    )

    with catalogue_tab:
        render_readers_catalogue(use_cases)

    with create_tab:
        render_create_reader_form(use_cases)

    with update_tab:
        render_update_reader_form(use_cases)

    with admin_tab:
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
