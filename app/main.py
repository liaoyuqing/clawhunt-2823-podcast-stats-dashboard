"""FastAPI application entry point."""
from __future__ import annotations

from fastapi import FastAPI

from .routers import podcast_stats

DESCRIPTION = (
    "Read-only statistics API behind the podcast content dashboard. "
    "Aggregates the daily listening roll-up, conversion attribution, "
    "subscriptions and the production workflow log. "
    "Authentication is delegated to S2-IAM; see app/deps.py for the stub."
)


def create_app() -> FastAPI:
    application = FastAPI(
        title="Podcast Content Dashboard Stats API",
        version="1.0.0",
        description=DESCRIPTION,
    )
    application.include_router(podcast_stats.router)

    @application.get("/healthz", tags=["ops"])
    def healthz() -> dict:
        return {"status": "ok"}

    return application


app = create_app()
