
"""Streamlit application entry point."""

import streamlit as st

from libracore.bootstrap import (
    ApplicationContainer,
    create_application_container,
)
from libracore.config import Settings


@st.cache_resource
def get_application_container() -> ApplicationContainer:
    """Create and cache the application container."""
    settings = Settings.from_environment()
    return create_application_container(settings)


def main() -> None:
    """Run the LibraCore multipage application."""
    st.set_page_config(
        page_title="LibraCore",
        page_icon="📚",
        layout="wide",
    )

    get_application_container()

    books_page = st.Page(
        "pages/books.py",
        title="Books",
        icon="📚",
        default=True,
    )

    readers_page = st.Page(
        "pages/readers.py",
        title="Readers",
        icon="👥",
    )

    navigation = st.navigation(
        {
            "Library Management": [
                books_page,
                readers_page,
            ],
        }
    )

    navigation.run()


if __name__ == "__main__":
    main()
