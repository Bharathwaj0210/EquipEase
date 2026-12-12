"""Service layer for equipment booking operations."""

import uuid
from typing import Any

from sqlalchemy import and_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from database.connection import get_db_session
from database.models import Booking
from services.equipment_service import (
    find_available_alternatives,
    resolve_equipment,
)
from utils.validators import (
    parse_iso_datetime,
    validate_non_empty,
    validate_time_range,
)


def _generate_booking_code() -> str:
    return f"EQ-{uuid.uuid4().hex[:6].upper()}"


def _booking_to_dict(booking: Booking) -> dict[str, Any]:
    return {
        "id": booking.id,
        "booking_code": booking.booking_code,
        "equipment_id": booking.equipment_id,
        "equipment_name": booking.equipment.name if booking.equipment else None,
        "user_name": booking.user_name,
        "purpose": booking.purpose,
        "start_time": booking.start_time.isoformat(),
        "end_time": booking.end_time.isoformat(),
        "status": booking.status,
    }


def check_availability(
    equipment_query: str | int,
    start_time_iso: str,
    end_time_iso: str,
) -> dict[str, Any]:
    """Check real-time availability for equipment in the requested time window."""
    start_dt = parse_iso_datetime(start_time_iso, "start_time")
    end_dt = parse_iso_datetime(end_time_iso, "end_time")
    validate_time_range(start_dt, end_dt, require_future=True)

    with get_db_session() as session:
        eq = resolve_equipment(session, equipment_query)
        if not eq:
            return {
                "found": False,
                "available": False,
                "message": f"No equipment matching {equipment_query!r} was found.",
            }

        if eq.status != "available":
            alternatives = find_available_alternatives(
                session, eq.id, eq.category, start_dt, end_dt
            )
            return {
                "found": True,
                "available": False,
                "equipment": {"id": eq.id, "name": eq.name, "status": eq.status},
                "message": f"{eq.name} is currently marked as {eq.status}.",
                "alternatives": alternatives,
            }

        conflicts = session.scalars(
            select(Booking).where(
                and_(
                    Booking.equipment_id == eq.id,
                    Booking.status == "confirmed",
                    Booking.start_time < end_dt,
                    Booking.end_time > start_dt,
                )
            )
        ).all()

        if conflicts:
            alternatives = find_available_alternatives(
                session, eq.id, eq.category, start_dt, end_dt
            )
            return {
                "found": True,
                "available": False,
                "equipment": {"id": eq.id, "name": eq.name, "status": eq.status},
                "message": f"{eq.name} is already booked during the requested time.",
                "conflicts": [
                    {
                        "booking_code": c.booking_code,
                        "start_time": c.start_time.isoformat(),
                        "end_time": c.end_time.isoformat(),
                    }
                    for c in conflicts
                ],
                "alternatives": alternatives,
            }

        return {
            "found": True,
            "available": True,
            "equipment": {"id": eq.id, "name": eq.name, "category": eq.category},
            "message": f"{eq.name} is available for the requested time.",
        }


def create_booking(
    equipment_query: str | int,
    user_name: str,
    purpose: str,
    start_time_iso: str,
    end_time_iso: str,
) -> dict[str, Any]:
    """Create a confirmed booking inside a database transaction."""
    clean_user = validate_non_empty(user_name, "user_name")
    clean_purpose = validate_non_empty(purpose, "purpose")
    start_dt = parse_iso_datetime(start_time_iso, "start_time")
    end_dt = parse_iso_datetime(end_time_iso, "end_time")
    validate_time_range(start_dt, end_dt, require_future=True)

    try:
        with get_db_session() as session:
            eq = resolve_equipment(session, equipment_query)
            if not eq:
                return {
                    "success": False,
                    "message": f"No equipment matching {equipment_query!r} was found.",
                }

            if eq.status != "available":
                alternatives = find_available_alternatives(
                    session, eq.id, eq.category, start_dt, end_dt
                )
                return {
                    "success": False,
                    "message": f"{eq.name} is currently {eq.status} and cannot be booked.",
                    "alternatives": alternatives,
                }

            booking = Booking(
                booking_code=_generate_booking_code(),
                equipment_id=eq.id,
                user_name=clean_user,
                purpose=clean_purpose,
                start_time=start_dt,
                end_time=end_dt,
                status="confirmed",
            )
            session.add(booking)
            session.flush()
            session.refresh(booking)
            result = _booking_to_dict(booking)
            result["equipment_name"] = eq.name

        return {
            "success": True,
            "message": f"Booking {result['booking_code']} confirmed for {result['equipment_name']}.",
            "booking": result,
        }
    except IntegrityError:
        with get_db_session() as session:
            eq = resolve_equipment(session, equipment_query)
            alternatives = (
                find_available_alternatives(
                    session, eq.id, eq.category, start_dt, end_dt
                )
                if eq
                else []
            )
        return {
            "success": False,
            "message": "Booking conflict: this equipment is already reserved during the requested time.",
            "alternatives": alternatives,
        }


def get_bookings(
    user_name: str | None = None,
    booking_code: str | None = None,
    status: str | None = None,
) -> list[dict[str, Any]]:
    """Retrieve bookings filtered by user_name, booking_code, and/or status."""
    with get_db_session() as session:
        stmt = (
            select(Booking)
            .options(joinedload(Booking.equipment))
            .order_by(Booking.start_time.asc())
        )

        if user_name and user_name.strip():
            stmt = stmt.where(Booking.user_name.ilike(f"%{user_name.strip()}%"))
        if booking_code and booking_code.strip():
            stmt = stmt.where(Booking.booking_code == booking_code.strip().upper())
        if status and status.strip():
            stmt = stmt.where(Booking.status == status.strip().lower())

        bookings = session.scalars(stmt).all()
        return [_booking_to_dict(b) for b in bookings]


def modify_booking(
    booking_code: str,
    start_time_iso: str | None = None,
    end_time_iso: str | None = None,
    purpose: str | None = None,
) -> dict[str, Any]:
    """Modify an existing confirmed booking's time window or purpose."""
    code = validate_non_empty(booking_code, "booking_code").upper()

    try:
        with get_db_session() as session:
            booking = session.scalar(
                select(Booking)
                .options(joinedload(Booking.equipment))
                .where(Booking.booking_code == code)
            )
            if not booking:
                return {"success": False, "message": f"Booking {code} not found."}
            if booking.status == "cancelled":
                return {
                    "success": False,
                    "message": f"Booking {code} is cancelled and cannot be modified.",
                }

            new_start = (
                parse_iso_datetime(start_time_iso, "start_time")
                if start_time_iso and start_time_iso.strip()
                else booking.start_time
            )
            new_end = (
                parse_iso_datetime(end_time_iso, "end_time")
                if end_time_iso and end_time_iso.strip()
                else booking.end_time
            )
            validate_time_range(new_start, new_end, require_future=True)

            booking.start_time = new_start
            booking.end_time = new_end
            if purpose and purpose.strip():
                booking.purpose = purpose.strip()

            session.flush()
            session.refresh(booking)
            result = _booking_to_dict(booking)

        return {
            "success": True,
            "message": f"Booking {code} updated successfully.",
            "booking": result,
        }
    except IntegrityError:
        return {
            "success": False,
            "message": f"Cannot modify booking {code}: the new time slot conflicts with another active reservation.",
        }


def cancel_booking(booking_code: str) -> dict[str, Any]:
    """Cancel an existing booking by its booking_code."""
    code = validate_non_empty(booking_code, "booking_code").upper()

    with get_db_session() as session:
        booking = session.scalar(
            select(Booking)
            .options(joinedload(Booking.equipment))
            .where(Booking.booking_code == code)
        )
        if not booking:
            return {"success": False, "message": f"Booking {code} not found."}
        if booking.status == "cancelled":
            return {
                "success": True,
                "message": f"Booking {code} is already cancelled.",
                "booking": _booking_to_dict(booking),
            }

        booking.status = "cancelled"
        session.flush()
        session.refresh(booking)
        result = _booking_to_dict(booking)

    return {
        "success": True,
        "message": f"Booking {code} has been cancelled.",
        "booking": result,
    }
