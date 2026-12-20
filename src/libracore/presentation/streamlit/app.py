"""Streamlit application entry point."""

import streamlit as st

from libracore.presentation.streamlit.container import (
    get_application_container,
)
from libracore.presentation.streamlit.theme import (
    apply_theme,
    render_theme_selector,
)


def main() -> None:
    st.set_page_config(
        page_title="LibraCore | Library Management",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    get_application_container()

    st.sidebar.markdown(
        """
        # 📚 LibraCore

        <p style="color: var(--text-secondary);">
            Your library, beautifully organized.
        </p>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.divider()

    selected_theme = render_theme_selector()
    apply_theme(selected_theme)

    st.sidebar.divider()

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

    loans_page = st.Page(
        "pages/loans.py",
        title="Loans",
        icon="📖",
    )

    navigation = st.navigation(
        {
            "LIBRARY MANAGEMENT": [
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
