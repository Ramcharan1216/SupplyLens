"""ORM metadata checks that never touch an application database."""

from runpy import run_path

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Column,
    ForeignKey,
    Index,
    MetaData,
    String,
    Table,
    UniqueConstraint,
)

from app.db import base
from app.db.base import NAMING_CONVENTION


def test_base_has_no_business_tables_and_uses_naming_convention() -> None:
    # Collection may already have imported app.models. Test the base in isolation.
    Base = run_path(base.__file__)["Base"]
    assert Base.metadata.tables == {}
    assert Base.metadata.naming_convention == NAMING_CONVENTION

    isolated = MetaData(naming_convention=NAMING_CONVENTION)
    Table("stores", isolated, Column("id", BigInteger, primary_key=True))
    sample = Table(
        "sample",
        isolated,
        Column("id", BigInteger, primary_key=True),
        Column("store_id", BigInteger, ForeignKey("stores.id")),
        Column("code", String(20)),
        UniqueConstraint("code"),
        CheckConstraint("id > 0", name="positive_id"),
    )
    index = Index(None, sample.c.code)

    assert sample.primary_key.name == "pk_sample"
    assert next(iter(sample.foreign_key_constraints)).name == "fk_sample_store_id_stores"
    assert next(c for c in sample.constraints if isinstance(c, UniqueConstraint)).name == "uq_sample_code"
    assert next(c for c in sample.constraints if isinstance(c, CheckConstraint)).name == "ck_sample_positive_id"
    assert index.name == "ix_sample_code"
    assert Base.metadata.tables == {}
