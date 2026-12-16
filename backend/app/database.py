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


def _normalize_database_url(raw: str | None) -> str:
    """Normalize provider-style Postgres URLs for SQLAlchemy 2.x + psycopg 3."""
    url = (raw or "").strip()
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


DATABASE_URL = _normalize_database_url(os.getenv("SKILLBRIDGE_DB_URL")) or f"sqlite:///{DEFAULT_DB_PATH.as_posix()}"


def safe_database_label(url: str) -> str:
    """Return a credential-free database locator safe for API responses."""
    try:
        from sqlalchemy.engine import make_url

        return make_url(url).render_as_string(hide_password=True)
    except Exception:
        # Never risk leaking credentials if a URL cannot be parsed.
        return "configured" if not (url or "").startswith("sqlite") else "sqlite"


connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine_kwargs = {"future": True, "pool_pre_ping": True}
if not DATABASE_URL.startswith("sqlite"):
    engine_kwargs["pool_recycle"] = 300

engine = create_engine(DATABASE_URL, connect_args=connect_args, **engine_kwargs)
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
