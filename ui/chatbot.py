
"""EquipEase AI Assistant interface."""

import streamlit as st
from google.genai import types

from ai.gemini_client import generate_assistant_response
from ui.components import render_page_header


SUGGESTED_PROMPTS = [
    "Check equipment availability",
    "Show my reservations",
    "Book a projector",
    "Modify my reservation",
    "Cancel my reservation",
    "Show available equipment",
]


def _init_chat_state() -> None:
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! I am **EquipEase**, your AI Equipment Booking Assistant.\n\n"
                    "I can help you discover equipment, check real-time availability, "
                    "create reservations, and manage existing bookings.\n\n"
                    "What would you like to do today?"
                ),
            }
        ]

    if "gemini_history" not in st.session_state:
        st.session_state.gemini_history = []


def _handle_user_prompt(prompt: str) -> None:
    st.session_state.chat_messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("EquipEase is processing your request..."):
            try:
                reply = generate_assistant_response(
                    user_message=prompt,
                    history=st.session_state.gemini_history,
                )

                if not reply:
                    reply = "The request was processed, but no response was returned."

                st.markdown(reply)

                st.session_state.chat_messages.append(
                    {"role": "assistant", "content": reply}
                )

                st.session_state.gemini_history.extend(
                    [
                        types.Content(
                            role="user",
                            parts=[types.Part.from_text(text=prompt)],
                        ),
                        types.Content(
                            role="model",
                            parts=[types.Part.from_text(text=reply)],
                        ),
                    ]
                )

            except Exception as exc:
                error_message = f"Assistant error: {exc}"
                st.error(error_message)

                st.session_state.chat_messages.append(
                    {"role": "assistant", "content": error_message}
                )


def render_chatbot_page() -> None:
    """Render the EquipEase conversational assistant."""

    render_page_header(
        "AI Assistant",
        "Your intelligent assistant for equipment discovery and reservation management.",
        icon="smart_toy",
    )

    _init_chat_state()

    # Assistant status and clear button
    status_col, clear_col = st.columns([5, 1])

    with status_col:
        st.markdown(
            """
            <div style="display:flex;align-items:center;gap:10px;
                        padding:12px 0;margin-bottom:12px;">
                <span style="height:11px;width:11px;background:#16A34A;
                             border-radius:50%;display:inline-block;"></span>
                <span style="font-weight:700;color:#334155;">
                    AI ASSISTANT
                </span>
                <span style="color:#64748B;font-size:14px;">
                    Powered by Google Gemini
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with clear_col:
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.chat_messages = []
            st.session_state.gemini_history = []
            _init_chat_state()
            st.rerun()

    st.divider()

    # Suggested prompts
    st.markdown("### Quick Actions")
    st.caption("Select an action to get started.")

    selected_prompt = None

    prompt_columns = st.columns(2, gap="medium")

    for idx, suggestion in enumerate(SUGGESTED_PROMPTS):
        with prompt_columns[idx % 2]:
            if st.button(
                suggestion,
                key=f"assistant_prompt_{idx}",
                use_container_width=True,
            ):
                selected_prompt = suggestion

    st.divider()

    # Conversation history
    st.markdown("### Conversation")

    chat_container = st.container()

    with chat_container:
        for message in st.session_state.chat_messages:
            with st.chat_message(
                message["role"],
                avatar="🤖" if message["role"] == "assistant" else "👤",
            ):
                st.markdown(message["content"])

    # Chat input
    typed_prompt = st.chat_input(
        "Ask EquipEase about equipment or reservations..."
    )

    active_prompt = selected_prompt or typed_prompt

    if active_prompt:
        _handle_user_prompt(active_prompt)
        st.rerun()
