"""User identity record. Authentication behavior belongs to a later task."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    Identity,
    String,
    Text,
    UniqueConstraint,
    func,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.session import AuthSession
    from app.models.store_membership import StoreMembership


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("email"),
        CheckConstraint("full_name ~ '[^[:space:]]'", name="full_name_nonblank"),
        CheckConstraint("password_hash ~ '[^[:space:]]'", name="password_hash_nonblank"),
        CheckConstraint(
            "email <> '' AND email = lower(email) "
            "AND email !~ '^[[:space:]]|[[:space:]]$'",
            name="email_normalized",
        ),
    )

    user_id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(254), nullable=False)
    password_hash: Mapped[str] = mapped_column(
        Text, nullable=False, deferred=True, deferred_raiseload=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=true())
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.current_timestamp()
    )

    store_memberships: Mapped[list[StoreMembership]] = relationship(
        back_populates="user", passive_deletes="all"
    )
    sessions: Mapped[list[AuthSession]] = relationship(
        back_populates="user", passive_deletes="all"
    )
