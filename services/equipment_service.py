"""Service layer for equipment inventory operations."""

from datetime import datetime
from typing import Any

from sqlalchemy import and_, exists, or_, select
from sqlalchemy.orm import Session

from database.connection import get_db_session
from database.models import Booking, Equipment


def _equipment_to_dict(eq: Equipment) -> dict[str, Any]:
    return {
        "id": eq.id,
        "name": eq.name,
        "category": eq.category,
        "description": eq.description,
        "status": eq.status,
    }


def list_equipment(
    category: str | None = None,
    search: str | None = None,
    status: str | None = "available",
) -> list[dict[str, Any]]:
    """List equipment filtered by optional category, search term, and status."""
    with get_db_session() as session:
        stmt = select(Equipment).order_by(Equipment.id.asc())

        if status:
            stmt = stmt.where(Equipment.status == status.strip().lower())
        if category and category.strip():
            stmt = stmt.where(Equipment.category.ilike(f"%{category.strip()}%"))
        if search and search.strip():
            term = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(Equipment.name.ilike(term), Equipment.description.ilike(term))
            )

        items = session.scalars(stmt).all()
        return [_equipment_to_dict(eq) for eq in items]


def resolve_equipment(session: Session, equipment_query: str | int) -> Equipment | None:
    """Find a single Equipment record by numeric ID, exact name, or partial name."""
    if isinstance(equipment_query, int) or (
        isinstance(equipment_query, str) and equipment_query.strip().isdigit()
    ):
        eq_id = int(equipment_query)
        return session.get(Equipment, eq_id)

    name_str = str(equipment_query).strip()
    if not name_str:
        return None

    exact = session.scalar(
        select(Equipment).where(Equipment.name.ilike(name_str))
    )
    if exact:
        return exact

    return session.scalar(
        select(Equipment).where(Equipment.name.ilike(f"%{name_str}%")).limit(1)
    )


def find_available_alternatives(
    session: Session,
    exclude_equipment_id: int,
    category: str,
    start_time: datetime,
    end_time: datetime,
    limit: int = 3,
) -> list[dict[str, Any]]:
    """Find available equipment without overlapping confirmed bookings in [start_time, end_time)."""
    overlap_exists = exists(
        select(Booking.id).where(
            and_(
                Booking.equipment_id == Equipment.id,
                Booking.status == "confirmed",
                Booking.start_time < end_time,
                Booking.end_time > start_time,
            )
        )
    )

    stmt = (
        select(Equipment)
        .where(
            and_(
                Equipment.id != exclude_equipment_id,
                Equipment.status == "available",
                ~overlap_exists,
            )
        )
        .order_by((Equipment.category == category).desc(), Equipment.id.asc())
        .limit(limit)
    )

    items = session.scalars(stmt).all()
    return [_equipment_to_dict(eq) for eq in items]
