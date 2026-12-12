"""Input and data validation helpers."""

from datetime import datetime, timezone


def parse_iso_datetime(value: str, field_name: str = "datetime") -> datetime:
    """Parse an ISO-8601 datetime string into a timezone-aware UTC datetime.

    Raises:
        ValueError: If the string cannot be parsed as a valid datetime.
    """
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} is required and must be a non-empty ISO-8601 string.")

    cleaned = value.strip()
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"

    try:
        dt = datetime.fromisoformat(cleaned)
    except ValueError as exc:
        raise ValueError(
            f"Invalid {field_name} format: {value!r}. Expected ISO-8601 (e.g. 2026-12-15T10:00:00+00:00)."
        ) from exc

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt


def validate_time_range(
    start_time: datetime,
    end_time: datetime,
    require_future: bool = True,
) -> None:
    """Validate that start_time < end_time and optionally that start_time is in the future.

    Raises:
        ValueError: If the time range is invalid or in the past.
    """
    if end_time <= start_time:
        raise ValueError("end_time must be strictly after start_time.")

    if require_future:
        now = datetime.now(timezone.utc)
        if start_time < now:
            raise ValueError("Cannot book or reschedule into the past.")


def validate_non_empty(value: str, field_name: str) -> str:
    """Ensure a string field is non-empty after stripping whitespace."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} cannot be empty.")
    return value.strip()
