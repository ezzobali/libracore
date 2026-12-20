"""Streamlit application container."""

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
