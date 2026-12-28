"""SupplyLens HTTP application."""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.db.connection import check_database_connection, dispose_engine


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Release the database engine at application shutdown."""
    try:
        yield
    finally:
        dispose_engine()


app = FastAPI(
    title="SupplyLens",
    description=(
        "Supply chain intelligence for small retail businesses. "
        "This API exposes service and database connectivity health checks."
    ),
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/api/health")
def get_health() -> dict[str, str]:
    """Report that the API process can serve requests."""
    return {"status": "ok", "service": "SupplyLens"}


@app.get("/api/health/db")
def get_database_health() -> JSONResponse:
    """Report connectivity without disclosing internal connection details."""
    try:
        connected = check_database_connection()
    except (ValidationError, SQLAlchemyError, OSError, ValueError, RuntimeError):
        connected = False

    if not connected:
        return JSONResponse(
            status_code=503,
            content={"status": "unavailable", "database": "disconnected"},
        )
    return JSONResponse(
        status_code=200,
        content={"status": "ok", "database": "connected"},
    )
