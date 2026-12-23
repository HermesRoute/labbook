from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date, datetime
from typing import Optional

from app.models import StudySession, Project, Cert

class Repository(ABC):
    @abstractmethod
    def add_session(
        self,
        date: date,
        hours: float,
        type: str,
        ref_name: str, 
        notes: Optional[str] = None, 
    ) -> StudySession:
        ...

    @abstractmethod
    def list_sessions(
        self,
        type: Optional[str] = None,
        ref_name: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[StudySession]:
        ...

    @abstractmethod
    def get_heatmap_data(
        self, 
        start_date: Optional[date] = None, 
        end_date: Optional[date] = None,
    ) -> dict[date, float]:
        ...

    @abstractmethod
    def add_cert(
        self,
        name: str,
        category: str,
        status: Optional[str] = "planned",
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
        total_hours: float = 0.0,
        vendor_url: Optional[str] = None,
    ) -> Cert:                 
        ...

    @abstractmethod
    def list_certs(
        self,
        name: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
    ) -> list[Cert]:
        ...

    @abstractmethod
    def list_completed_certs(
        self,
        category: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
    ) -> list[Cert]:
        ...

    @abstractmethod
    def update_cert(
        self,
        id: int,
        name: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
        vendor_url: Optional[str] = None,
    ) -> Cert:
        ...

    @abstractmethod
    def add_project(
        self,
        name: str,
        description: str,
        status: Optional[str] = "active",
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
        total_hours: float = 0.0,
        github_url: Optional[str] = None,
    ) -> Project:
        ...

    @abstractmethod
    def list_projects(
        self,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
    ) -> list[Project]:
        ...

    @abstractmethod
    def update_project(
        self,
        id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
        github_url: Optional[str] = None,
    ) -> Project:
        ...

    @abstractmethod
    def get_weekly_trends(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[dict[str, str | float]]:
        ...

    @abstractmethod
    def get_hours_by_ref(
        self,
        ref_name: Optional[str] = None
    ) -> list[dict[str, str | float]]:
        ...