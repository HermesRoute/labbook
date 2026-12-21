from __future__ import annotations

from fastapi import FastAPI

def create_app() -> FastAPI:
    app = FastAPI(
        title="Labbook",
        version="0.1.0",
    )

    @app.get("/api/health")
    def get_health() -> dict[str, str]:
        return {"status": "ok"}

    return app

app = create_app()