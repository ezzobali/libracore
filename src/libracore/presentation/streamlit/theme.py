"""Elegant Library theme management."""

from pathlib import Path
from typing import Literal

import streamlit as st

ThemeName = Literal["Light", "Dark"]

STYLES_DIR = Path(__file__).parent / "styles"


def apply_theme(theme: ThemeName) -> None:
    """Load and apply the selected application theme."""
    css_file = STYLES_DIR / f"{theme.lower()}.css"
    css = css_file.read_text(encoding="utf-8")

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True,
    )


def render_theme_selector() -> ThemeName:
    """Display the theme selector in the sidebar."""
    if "libracore_theme" not in st.session_state:
        st.session_state["libracore_theme"] = "Light"

    return st.sidebar.selectbox(
        "Appearance",
        options=["Light", "Dark"],
        format_func=lambda value: "☀️ Light" if value == "Light" else "🌙 Dark",
        key="libracore_theme",
    )
