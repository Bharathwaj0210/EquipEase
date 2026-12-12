"""Google Gemini API client wrapper using the google-genai SDK."""

from google import genai
from google.genai import types
from google.genai.errors import APIError

from ai.prompts import get_system_prompt
from ai.tools import TOOL_FUNCTIONS
from config.settings import GEMINI_API_KEY, GEMINI_MODEL, validate_settings


def get_gemini_client() -> genai.Client:
    """Initialize and return a Google Gemini API client."""
    validate_settings(require_gemini=True, require_database=False)
    return genai.Client(
        api_key=GEMINI_API_KEY,
        http_options={"api_version": "v1beta"},
    )


def test_gemini_connection() -> str:
    """Send a minimal prompt to verify Gemini API connectivity.

    Returns:
        The model's text response.
    """
    client = get_gemini_client()
    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents="Reply with OK.",
        )
        return (response.text or "").strip()
    except APIError as exc:
        raise ConnectionError(f"Gemini API connection test failed: {exc}") from exc


def generate_assistant_response(
    user_message: str,
    history: list[types.Content] | None = None,
) -> str:
    """Run a conversational turn with native Gemini function calling.

    Args:
        user_message: The user's natural-language message.
        history: Optional prior conversation turns as google-genai Content objects.

    Returns:
        The assistant's final text response after any tool calls.
    """
    client = get_gemini_client()
    contents: list[types.Content | str] = list(history) if history else []
    contents.append(user_message)

    config = types.GenerateContentConfig(
        system_instruction=get_system_prompt(),
        tools=TOOL_FUNCTIONS,
        temperature=0.2,
    )

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=contents,
            config=config,
        )
        return (response.text or "").strip()
    except APIError as exc:
        status_code = getattr(exc, "code", None)
        if status_code == 429:
            raise RuntimeError(
                "Gemini API rate limit reached (429). Please wait a moment and try again."
            ) from exc
        if status_code == 503:
            raise RuntimeError(
                "Gemini service is temporarily busy (503). Please try again shortly."
            ) from exc
        raise RuntimeError(f"Gemini request failed: {exc}") from exc
