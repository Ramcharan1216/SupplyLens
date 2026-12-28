"""One synchronous SQLAlchemy session per future request or unit of work."""

from collections.abc import Iterator

from sqlalchemy.orm import Session

from app.db.connection import get_engine


def get_session() -> Iterator[Session]:
    """Yield a session; only the business service may commit its writes."""
    session = Session(bind=get_engine(), autoflush=False, expire_on_commit=False)
    try:
        yield session
    except BaseException:
        session.rollback()
        raise
    finally:
        session.close()
