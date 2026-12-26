"""SupplyLens HTTP application."""

from fastapi import FastAPI

app = FastAPI(
    title="SupplyLens",
    description=(
        "Supply chain intelligence for small retail businesses. "
        "This initial API exposes service health only."
    ),
    version="0.1.0",
)


@app.get("/api/health")
def get_health() -> dict[str, str]:
    """Report that the API process can serve requests."""
    return {"status": "ok", "service": "SupplyLens"}
