"""Alembic environment for the SupplyLens PostgreSQL schema."""

from alembic import context

from app.db.base import Base
from app.db.connection import dispose_engine, get_engine
import app.models  # Register mapped tables for future autogeneration.

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Render PostgreSQL SQL without loading settings or opening a connection."""
    context.configure(
        dialect_name="postgresql",
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Use the application's validated settings and shared engine configuration."""
    try:
        with get_engine().connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                compare_type=True,
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        dispose_engine()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
