"""SQLAlchemy ORM models for multi-user profiles, workspaces, and resumes."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    """One career profile. Every user-specific record hangs off ``User.id``."""

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)

    # Personal / career information captured by the Create New Profile form.
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    education: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    college: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    current_role: Mapped[str] = mapped_column(String(120), nullable=False)
    target_role: Mapped[str] = mapped_column(String(80), nullable=False, default="ai_ml_engineer")
    years_experience: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    current_skills: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    career_domain: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    transition_details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    initials: Mapped[str] = mapped_column(String(4), nullable=False, default="SB")
    is_demo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # Per-user analysis workspace: skills, diagnostics, readiness history,
    # resume screening, raw evidence. Never shared between users.
    workspace: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    resumes: Mapped[list["ResumeDocument"]] = relationship(
        back_populates="user", cascade="all, delete-orphan", order_by="ResumeDocument.created_at.desc()"
    )


class ResumeDocument(Base):
    """A resume/screening artifact that belongs to exactly one user."""

    __tablename__ = "resume_documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    filename: Mapped[Optional[str]] = mapped_column(String(260), nullable=True)
    mime_type: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    extracted_text: Mapped[str] = mapped_column(Text, nullable=False, default="")
    screening: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    target_role: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user: Mapped[User] = relationship(back_populates="resumes")


class AppState(Base):
    """Tiny key/value table used to remember the globally active profile."""

    __tablename__ = "app_state"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )
