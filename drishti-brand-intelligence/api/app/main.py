import logging

from fastapi import FastAPI
from sqlalchemy import select, text

from .db import get_engine, global_session
from .models import SourceRegistry
from .routers import auth, brands, dashboard

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Drishti API",
    version="0.1.0",
    description="Brand and market intelligence for Indian companies. Phase 1: auth, tenancy, brand graph, "
                "simulated dashboard data.",
)
# No CORS middleware on purpose: the web app reaches the API through its own origin (Next.js rewrite),
# which keeps session cookies first-party and blocks cross-site requests.
app.include_router(auth.router)
app.include_router(brands.router)
app.include_router(dashboard.router)


@app.get("/health")
def health() -> dict:
    with get_engine().connect() as c:
        c.execute(text("SELECT 1"))
    return {"ok": True}


@app.get("/v1/sources")
def sources() -> list[dict]:
    """The source registry: every data source with its method and legal basis."""
    with global_session() as db:
        return [{"key": s.key, "domain": s.domain, "method": s.method, "legal_basis": s.legal_basis,
                 "rate_limit_per_min": s.rate_limit_per_min, "enabled": s.enabled}
                for s in db.scalars(select(SourceRegistry).order_by(SourceRegistry.key))]
