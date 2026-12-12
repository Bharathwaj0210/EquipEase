"""Tool definitions for Gemini native function calling."""

from typing import Any

from services import booking_service, equipment_service


def check_availability(equipment: str, start_time: str, end_time: str) -> dict[str, Any]:
    """Check whether an equipment item is available for a given time range.

    Args:
        equipment: Equipment name, partial name, or numeric ID.
        start_time: Start of the requested slot in ISO-8601 format.
        end_time: End of the requested slot in ISO-8601 format.
    """
    try:
        return booking_service.check_availability(equipment, start_time, end_time)
    except ValueError as exc:
        return {"found": False, "available": False, "error": str(exc)}


def create_booking(
    equipment: str,
    user_name: str,
    purpose: str,
    start_time: str,
    end_time: str,
) -> dict[str, Any]:
    """Create a new confirmed equipment reservation.

    Args:
        equipment: Equipment name, partial name, or numeric ID.
        user_name: Full name of the person making the reservation.
        purpose: Reason or project for using the equipment.
        start_time: Start of the reservation in ISO-8601 format.
        end_time: End of the reservation in ISO-8601 format.
    """
    try:
        return booking_service.create_booking(
            equipment_query=equipment,
            user_name=user_name,
            purpose=purpose,
            start_time_iso=start_time,
            end_time_iso=end_time,
        )
    except ValueError as exc:
        return {"success": False, "error": str(exc)}


def get_bookings(
    user_name: str = "",
    booking_code: str = "",
    status: str = "",
) -> dict[str, Any]:
    """Retrieve reservations filtered by user name, booking code, or status.

    Args:
        user_name: Optional user name filter.
        booking_code: Optional exact booking code (e.g., EQ-1A2B3C).
        status: Optional status filter ('confirmed' or 'cancelled').
    """
    bookings = booking_service.get_bookings(
        user_name=user_name or None,
        booking_code=booking_code or None,
        status=status or None,
    )
    return {"count": len(bookings), "bookings": bookings}


def modify_booking(
    booking_code: str,
    start_time: str = "",
    end_time: str = "",
    purpose: str = "",
) -> dict[str, Any]:
    """Modify an existing confirmed booking's time window or purpose.

    Args:
        booking_code: The unique booking code (e.g., EQ-1A2B3C).
        start_time: Optional new start time in ISO-8601 format.
        end_time: Optional new end time in ISO-8601 format.
        purpose: Optional updated purpose.
    """
    try:
        return booking_service.modify_booking(
            booking_code=booking_code,
            start_time_iso=start_time or None,
            end_time_iso=end_time or None,
            purpose=purpose or None,
        )
    except ValueError as exc:
        return {"success": False, "error": str(exc)}


def cancel_booking(booking_code: str) -> dict[str, Any]:
    """Cancel an existing equipment reservation.

    Args:
        booking_code: The unique booking code (e.g., EQ-1A2B3C).
    """
    try:
        return booking_service.cancel_booking(booking_code=booking_code)
    except ValueError as exc:
        return {"success": False, "error": str(exc)}


def list_equipment(category: str = "", search: str = "") -> dict[str, Any]:
    """List available equipment, optionally filtered by category or search keyword.

    Args:
        category: Optional category filter (e.g., Photography, Audio, Computing).
        search: Optional keyword to match equipment name or description.
    """
    items = equipment_service.list_equipment(
        category=category or None,
        search=search or None,
    )
    return {"count": len(items), "equipment": items}


TOOL_FUNCTIONS = [
    check_availability,
    create_booking,
    get_bookings,
    modify_booking,
    cancel_booking,
    list_equipment,
]
