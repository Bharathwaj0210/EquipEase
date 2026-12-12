"""Database engine and session management."""

from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from config.settings import DATABASE_URL, validate_settings


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""


def _normalize_database_url(url: str) -> str:
    """Normalize PostgreSQL URLs to explicitly use the psycopg2 driver."""
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg2://", 1)
    if url.startswith("postgresql+psycopg://"):
        return url.replace("postgresql+psycopg://", "postgresql+psycopg2://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return url


def get_engine() -> Engine:
    """Create and return a SQLAlchemy engine configured for Neon PostgreSQL."""
    validate_settings(require_gemini=False, require_database=True)
    db_url = _normalize_database_url(DATABASE_URL)

    try:
        return create_engine(
            db_url,
            pool_pre_ping=True,
            pool_recycle=300,
        )
    except Exception as exc:
        raise ConnectionError(f"Failed to create database engine: {exc}") from exc


_engine: Engine | None = None
_SessionLocal: sessionmaker[Session] | None = None


def get_session_factory() -> sessionmaker[Session]:
    """Return a lazily initialized SQLAlchemy session factory."""
    global _engine, _SessionLocal
    if _SessionLocal is None:
        _engine = get_engine()
        _SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=_engine,
        )
    return _SessionLocal


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """Provide a transactional scope around a series of database operations."""
    session_factory = get_session_factory()
    session = session_factory()
    try:
        yield session
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    finally:
        session.close()


def test_db_connection() -> bool:
    """Verify PostgreSQL connectivity by executing a lightweight query."""
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except (EnvironmentError, SQLAlchemyError, ConnectionError) as exc:
        raise ConnectionError(f"Database connection test failed: {exc}") from exc
