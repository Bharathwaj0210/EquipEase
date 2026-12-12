"""Application settings and environment configuration."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH)


def _get_secret(key: str) -> str:
    """Read a configuration value from environment variables or Streamlit secrets."""
    value = os.getenv(key, "").strip()
    if value:
        return value

    try:
        import streamlit as st

        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass

    return ""


GEMINI_API_KEY: str = _get_secret("GEMINI_API_KEY")
DATABASE_URL: str = _get_secret("DATABASE_URL")
GEMINI_MODEL: str = "gemini-flash-latest"


def validate_settings(
    require_gemini: bool = True,
    require_database: bool = True,
) -> None:
    """Validate that required environment variables are configured.

    Raises:
        EnvironmentError: If any required environment variable is missing or empty.
    """
    missing: list[str] = []

    if require_gemini and not GEMINI_API_KEY:
        missing.append("GEMINI_API_KEY")
    if require_database and not DATABASE_URL:
        missing.append("DATABASE_URL")

    if missing:
        vars_str = ", ".join(missing)
        raise EnvironmentError(
            f"Missing required environment variable(s): {vars_str}. "
            f"Please set them in {ENV_PATH} or Streamlit secrets."
        )
