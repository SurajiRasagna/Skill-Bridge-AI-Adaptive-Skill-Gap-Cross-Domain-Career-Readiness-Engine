"""SQLite + SQLAlchemy persistence layer for multi-user SkillBridge profiles.

The app historically mirrored browser profiles into a JSON file. This module
promotes that mirror into a real relational store (SQLite by default) while
keeping every user's workspace isolated in its own row.

Override the location with ``SKILLBRIDGE_DB_URL`` (any SQLAlchemy URL). Tests
set this to a throw-away SQLite file before importing the app.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "skillbridge.db"
DEFAULT_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
DATABASE_URL = os.getenv("SKILLBRIDGE_DB_URL") or f"sqlite:///{DEFAULT_DB_PATH.as_posix()}"

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    future=True,
)


class Base(DeclarativeBase):
    """Declarative base shared by every ORM model."""


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a scoped SQLAlchemy session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables and seed legacy users. Safe to call repeatedly."""
    from app import db_models  # noqa: F401  (import registers the tables)

    Base.metadata.create_all(bind=engine)
    try:
        from app.services.user_service import migrate_legacy_json_mirror

        migrate_legacy_json_mirror()
    except Exception:  # pragma: no cover - migration must never block startup
        pass
