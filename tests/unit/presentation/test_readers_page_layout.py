from unittest.mock import MagicMock

from libracore.presentation.streamlit.dependencies import ReaderUseCases
from libracore.presentation.streamlit.pages.readers import render_readers_page


def test_readers_page_displays_all_sections(monkeypatch) -> None:
    use_cases = MagicMock(spec=ReaderUseCases)

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.title",
        MagicMock(),
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.caption",
        MagicMock(),
    )

    tabs = [MagicMock() for _ in range(4)]
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.tabs",
        MagicMock(return_value=tabs),
    )

    # Administration contains two nested tabs: Archive and Restore.
    admin_tabs = [MagicMock() for _ in range(2)]
    tabs[3].__enter__.return_value = None

    # Mock nested tabs independently.
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.st.tabs",
        MagicMock(side_effect=[tabs, admin_tabs]),
    )

    catalogue_mock = MagicMock()
    create_mock = MagicMock()
    update_mock = MagicMock()
    archive_mock = MagicMock()
    restore_mock = MagicMock()

    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.render_readers_catalogue",
        catalogue_mock,
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.render_create_reader_form",
        create_mock,
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.render_update_reader_form",
        update_mock,
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.render_archive_reader_form",
        archive_mock,
    )
    monkeypatch.setattr(
        "libracore.presentation.streamlit.pages.readers.render_restore_reader_form",
        restore_mock,
    )

    render_readers_page(use_cases)

    catalogue_mock.assert_called_once_with(use_cases)
    create_mock.assert_called_once_with(use_cases)
    update_mock.assert_called_once_with(use_cases)
    archive_mock.assert_called_once_with(use_cases)
    restore_mock.assert_called_once_with(use_cases)
