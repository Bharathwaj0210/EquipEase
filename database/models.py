"""SQLAlchemy ORM models for EquipEase."""

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    DDL,
    ForeignKey,
    Integer,
    String,
    Text,
    event,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ExcludeConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.connection import Base


class Equipment(Base):
    """Represents a piece of bookable equipment."""

    __tablename__ = "equipment"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False, unique=True)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="available",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    bookings: Mapped[list["Booking"]] = relationship(
        "Booking",
        back_populates="equipment",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('available', 'maintenance', 'retired')",
            name="ck_equipment_valid_status",
        ),
    )

    def __repr__(self) -> str:
        return f"<Equipment(id={self.id}, name={self.name!r}, status={self.status!r})>"


class Booking(Base):
    """Represents an equipment reservation."""

    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    booking_code: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        unique=True,
        index=True,
    )
    equipment_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("equipment.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    user_name: Mapped[str] = mapped_column(String(120), nullable=False)
    purpose: Mapped[str] = mapped_column(Text, nullable=False)
    start_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    end_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="confirmed",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    equipment: Mapped["Equipment"] = relationship(
        "Equipment",
        back_populates="bookings",
    )

    __table_args__ = (
        CheckConstraint(
            "end_time > start_time",
            name="ck_bookings_valid_time_range",
        ),
        CheckConstraint(
            "status IN ('confirmed', 'cancelled')",
            name="ck_bookings_valid_status",
        ),
        ExcludeConstraint(
            ("equipment_id", "="),
            (func.tstzrange(start_time, end_time, "[)"), "&&"),
            name="excl_bookings_no_overlap_active",
            where=text("status = 'confirmed'"),
            using="gist",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<Booking(id={self.id}, code={self.booking_code!r}, "
            f"equipment_id={self.equipment_id}, status={self.status!r})>"
        )


# Ensure btree_gist extension exists before creating the GiST exclusion constraint.
event.listen(
    Base.metadata,
    "before_create",
    DDL("CREATE EXTENSION IF NOT EXISTS btree_gist"),
)
