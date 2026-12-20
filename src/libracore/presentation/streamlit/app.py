"""Streamlit application entry point."""

import streamlit as st

from libracore.presentation.streamlit.container import (
    get_application_container,
)


def main() -> None:
    st.set_page_config(
        page_title="LibraCore",
        page_icon="📚",
        layout="wide",
    )

    get_application_container()

    dashboard_page = st.Page(
        "pages/dashboard.py",
        title="Dashboard",
        icon="📊",
        default=True,
    )

    books_page = st.Page(
        "pages/books.py",
        title="Books",
        icon="📚",
    )

    readers_page = st.Page(
        "pages/readers.py",
        title="Readers",
        icon="👥",
    )

    loans_page = st.Page("pages/loans.py", title="Loans", icon="📖")

    navigation = st.navigation(
        {
            "Library Management": [
                dashboard_page,
                books_page,
                readers_page,
                loans_page,
            ]
        }
    )

    navigation.run()


if __name__ == "__main__":
    main()
