from __future__ import annotations

import os
from fastapi import FastAPI, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from datetime import date

from app.schemas import (
    SessionCreate,
    SessionRead,
    CertCreate,
    CertRead,
    CertUpdate,
    ProjectCreate,
    ProjectRead,
    ProjectUpdate,
)

from app.auth import require_auth

def create_app() -> FastAPI:
    app = FastAPI(
        title="Labbook",
        version="0.1.0",
    )
        
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:8080",
            "http://localhost:8501",
            "https://labbook.hermesroute.com",
            "https://labbook-azure.hermesroute.com",
            "https://labbook-aws.hermesroute.com",
            "https://labbook-cloudflare.hermesroute.com",
        ],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    if os.environ.get("DB_BACKEND") == "cosmos":
        from app.db.cosmos import CosmosDBRepository
        repo = CosmosDBRepository()
    else:
        from app.db.sqlite import SQLiteRepository
        repo = SQLiteRepository()

    @app.get("/api/health")
    def get_health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/api/sessions", response_model=SessionRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_auth)])
    def add_session(body: SessionCreate) -> SessionRead:
        return repo.add_session(
            date=body.date,
            hours=body.hours,
            type=body.type,
            ref_name=body.ref_name,
            notes=body.notes,
        )

    @app.get("/api/sessions", response_model=list[SessionRead])
    def list_sessions(
        type: Optional[str] = None,
        ref_name: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[SessionRead]:
        return repo.list_sessions(
            type=type,
            ref_name=ref_name,
            start_date=start_date,
            end_date=end_date,
        )

    @app.get("/api/sessions/heatmap")
    def get_heatmap_data(
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> dict[date, float]:
        return repo.get_heatmap_data(
            start_date=start_date,
            end_date=end_date,
        )

    @app.get("/api/certs", response_model=list[CertRead])
    def list_certs(
        name: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
    ) -> list[CertRead]:
        return repo.list_certs(
            name=name,
            category=category,
            status=status,
            start_date=start_date,
            completed_date=completed_date,
        )

    @app.post("/api/certs", response_model=CertRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_auth)])
    def add_cert(body: CertCreate) -> CertRead:
        return repo.add_cert(
            name=body.name,
            category=body.category,
            status=body.status,
            start_date=body.start_date,
            completed_date=body.completed_date,
            total_hours=body.total_hours,
            vendor_url=body.vendor_url,
        )

    @app.get("/api/certs/completed", response_model=list[CertRead])
    def list_completed_certs(
        category: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
    ) -> list[CertRead]:
        return repo.list_completed_certs(
            category=category,
            start_date=start_date,
            completed_date=completed_date,
        )

    @app.patch("/api/certs/{id}", response_model=CertRead, dependencies=[Depends(require_auth)])
    def update_cert(id: str, body: CertUpdate) -> CertRead:
        return repo.update_cert(
            id=id,
            name=body.name,
            category=body.category,
            status=body.status,
            start_date=body.start_date,
            completed_date=body.completed_date,
            vendor_url=body.vendor_url,
        )

    @app.get("/api/projects", response_model=list[ProjectRead])
    def list_projects(
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
    ) -> list[ProjectRead]:
        return repo.list_projects(
            status=status,
            start_date=start_date,
            completed_date=completed_date,
        )

    @app.post("/api/projects", response_model=ProjectRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_auth)])
    def add_project(body: ProjectCreate) -> ProjectRead:
        return repo.add_project(
            name=body.name,
            description=body.description,
            status=body.status,
            start_date=body.start_date,
            completed_date=body.completed_date,
            total_hours=body.total_hours,
            github_url=body.github_url,
        )

    @app.patch("/api/projects/{id}", response_model=ProjectRead, dependencies=[Depends(require_auth)])
    def update_project(id: str, body: ProjectUpdate) -> ProjectRead:
        return repo.update_project(
            id=id,
            name=body.name,
            description=body.description,
            status=body.status,
            start_date=body.start_date,
            completed_date=body.completed_date,
            github_url=body.github_url,
        )

    @app.get("/api/stats/trends")
    def get_weekly_trends(
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[dict[str, str | float]]:
        return repo.get_weekly_trends(
            start_date=start_date,
            end_date=end_date,
        )

    @app.get("/api/stats/hours_by_ref")
    def get_hours_by_ref(ref_name: Optional[str] = None) -> list[dict[str, str | float]]:
        return repo.get_hours_by_ref(
            ref_name=ref_name,
        )

    return app

app = create_app()