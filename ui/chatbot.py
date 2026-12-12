"""Conversational chatbot UI module."""

import streamlit as st
from google.genai import types

from ai.gemini_client import generate_assistant_response
from ui.components import render_page_header


def _init_chat_state() -> None:
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! I am **EquipEase**, your AI Equipment Booking Assistant. "
                    "I can help you browse equipment, check availability, create reservations, "
                    "or modify and cancel existing bookings. How can I help you today?"
                ),
            }
        ]
    if "gemini_history" not in st.session_state:
        st.session_state.gemini_history = []


def render_chatbot_page() -> None:
    """Render the AI Assistant chat interface."""
    render_page_header(
        "AI Assistant",
        "Ask in natural language to check availability, book equipment, or manage reservations.",
    )
    _init_chat_state()

    col1, col2 = st.columns([6, 1])
    with col2:
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.pop("chat_messages", None)
            st.session_state.pop("gemini_history", None)
            st.rerun()

    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("e.g., Is the Sony Alpha camera available tomorrow from 2pm to 4pm?"):
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Checking with EquipEase..."):
                try:
                    reply = generate_assistant_response(
                        user_message=prompt,
                        history=st.session_state.gemini_history,
                    )
                    if not reply:
                        reply = "I completed the request, but no text response was returned."

                    st.markdown(reply)
                    st.session_state.chat_messages.append(
                        {"role": "assistant", "content": reply}
                    )
                    st.session_state.gemini_history.append(
                        types.Content(
                            role="user",
                            parts=[types.Part.from_text(text=prompt)],
                        )
                    )
                    st.session_state.gemini_history.append(
                        types.Content(
                            role="model",
                            parts=[types.Part.from_text(text=reply)],
                        )
                    )
                except Exception as exc:
                    st.error(f"Assistant error: {exc}")
