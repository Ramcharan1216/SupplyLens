"""Store record and its membership association."""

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
    func,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.store_membership import StoreMembership


class Store(Base):
    __tablename__ = "stores"
    __table_args__ = (
        CheckConstraint("currency ~ '[^[:space:]]'", name="currency_nonblank"),
        CheckConstraint("timezone ~ '[^[:space:]]'", name="timezone_nonblank"),
        CheckConstraint("store_name ~ '[^[:space:]]'", name="store_name_nonblank"),
        CheckConstraint(
            "business_type IN ('general_store', 'supermarket')",
            name="business_type_allowed",
        ),
        CheckConstraint(
            "operating_mode IN ('standalone', 'integration')",
            name="operating_mode_allowed",
        ),
    )

    store_id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    store_name: Mapped[str] = mapped_column(String(150), nullable=False)
    business_type: Mapped[str] = mapped_column(String(30), nullable=False)
    operating_mode: Mapped[str] = mapped_column(String(20), nullable=False)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, server_default="INR")
    timezone: Mapped[str] = mapped_column(
        String(64), nullable=False, server_default="Asia/Kolkata"
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=true())
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.current_timestamp()
    )

    store_memberships: Mapped[list[StoreMembership]] = relationship(
        back_populates="store", passive_deletes="all"
    )
