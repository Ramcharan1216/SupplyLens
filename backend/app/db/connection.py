"""Lazy, reusable PostgreSQL engine and a read-only connection probe."""

from threading import Lock

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, URL

from app.core.config import Settings, load_settings

_engine: Engine | None = None
_engine_lock = Lock()


def build_database_url(settings: Settings) -> URL:
    """Build a driver URL without string concatenation or logging secrets."""
    return URL.create(
        drivername="postgresql+psycopg",
        username=settings.db_user,
        password=settings.db_password.get_secret_value(),
        host=settings.db_host,
        port=settings.db_port,
        database=settings.db_name,
    )


def get_engine() -> Engine:
    """Create the engine on first use and reuse its connection pool."""
    global _engine

    if _engine is None:
        with _engine_lock:
            if _engine is None:
                settings = load_settings()
                _engine = create_engine(
                    build_database_url(settings),
                    pool_pre_ping=True,
                    pool_size=5,
                    max_overflow=2,
                    pool_timeout=5,
                    connect_args={"connect_timeout": 5},
                    echo=False,
                    hide_parameters=True,
                )
    return _engine


def check_database_connection() -> bool:
    """Run a read-only probe and return the connection to the pool."""
    with get_engine().connect() as connection:
        return connection.execute(text("SELECT 1")).scalar_one() == 1


def dispose_engine() -> None:
    """Release pooled connections when the application shuts down."""
    global _engine

    with _engine_lock:
        if _engine is not None:
            _engine.dispose()
            _engine = None
