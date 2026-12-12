"""Reusable Streamlit UI components."""

import streamlit as st


def inject_custom_css() -> None:
    """Apply clean, modern styling to the EquipEase Streamlit app."""
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        div[data-testid="stMetric"] {
            background-color: rgba(128, 128, 128, 0.08);
            border: 1px solid rgba(128, 128, 128, 0.2);
            border-radius: 10px;
            padding: 14px 18px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str) -> None:
    """Render a consistent page title and subtitle."""
    st.title(title)
    st.caption(subtitle)
    st.divider()
