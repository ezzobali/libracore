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
    st.set_page_config(
        page_title="LibraCore",
        page_icon="📚",
        layout="wide",
    )

    get_application_container()  # container = get_application_container()

    st.title("LibraCore")
    st.write("Library Management System")
    st.success("Application infrastructure initialized successfully.")


if __name__ == "__main__":
    main()
