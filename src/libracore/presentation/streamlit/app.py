"""Streamlit application entry point."""

import streamlit as st


def main() -> None:
    st.set_page_config(
        page_title="LibraCore",
        page_icon="📚",
        layout="wide",
    )
    st.title("LibraCore")
    st.write("Library Management System")


if __name__ == "__main__":
    main()
