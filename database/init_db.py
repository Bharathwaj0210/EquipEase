"""Database initialization utilities."""

from sqlalchemy import func, select

from database.connection import Base, get_db_session, get_engine
from database.models import Booking, Equipment  # noqa: F401 - register ORM models

SAMPLE_EQUIPMENT: list[dict[str, str]] = [
    {
        "name": "Sony Alpha A7 IV Camera",
        "category": "Photography",
        "description": "Full-frame mirrorless camera with 24-70mm f/2.8 lens kit.",
        "status": "available",
    },
    {
        "name": "DJI Ronin RS3 Gimbal",
        "category": "Video",
        "description": "3-axis motorized camera stabilizer for smooth video production.",
        "status": "available",
    },
    {
        "name": "Rode Wireless Pro Mic Kit",
        "category": "Audio",
        "description": "Dual-channel wireless lavalier microphone system with charging case.",
        "status": "available",
    },
    {
        "name": "Epson EB-L630U Laser Projector",
        "category": "Presentation",
        "description": "6200-lumen WUXGA laser projector for conference rooms and events.",
        "status": "available",
    },
    {
        "name": "MacBook Pro 16 M3 Max",
        "category": "Computing",
        "description": "High-performance workstation laptop for video editing and ML demos.",
        "status": "available",
    },
    {
        "name": "Saleae Logic Pro 16 Analyzer",
        "category": "Electronics Lab",
        "description": "16-channel USB logic analyzer for embedded hardware debugging.",
        "status": "available",
    },
    {
        "name": "Prusa MK4 3D Printer",
        "category": "Fabrication",
        "description": "High-speed FFF 3D printer for rapid prototyping and enclosures.",
        "status": "available",
    },
    {
        "name": "Godox SL-60W Studio Light Kit",
        "category": "Lighting",
        "description": "60W LED continuous studio light with softbox and stand.",
        "status": "available",
    },
]


def init_db() -> int:
    """Create all database tables and seed sample equipment if the table is empty.

    Returns:
        The number of equipment records inserted during this run.
    """
    engine = get_engine()
    Base.metadata.create_all(bind=engine)

    with get_db_session() as session:
        existing_count = session.scalar(select(func.count(Equipment.id))) or 0
        if existing_count > 0:
            return 0

        equipment_items = [Equipment(**item) for item in SAMPLE_EQUIPMENT]
        session.add_all(equipment_items)
        return len(equipment_items)


if __name__ == "__main__":
    inserted = init_db()
    if inserted:
        print(f"Database initialized. Inserted {inserted} sample equipment records.")
    else:
        print("Database initialized. Equipment table already populated; no records added.")
