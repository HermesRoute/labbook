from __future__ import annotations

from datetime import date, datetime
from typing import Optional
import os

from sqlalchemy import create_engine, func
from sqlalchemy.orm import Session

from app.models import Base, StudySession, Cert, Project
from app.db.base import Repository

class SQLiteRepository(Repository):
    def __init__(self, db_url: str = None):
        if db_url is None:
            db_path = os.environ.get("DB_PATH", "labbook.db")
            db_url = f"sqlite:///{db_path}"
        self.engine = create_engine(db_url)
        Base.metadata.create_all(self.engine)

    def add_session(
            self,
            date: date,
            hours: float,
            type: str,
            ref_name: str,
            notes: Optional[str] = None,
    ) -> StudySession:
        with Session(self.engine) as session:
            study_session = StudySession(
                date=date,
                hours=hours,
                type=type,
                ref_name=ref_name,
                notes=notes,
                created_at=datetime.now(),
            )
            session.add(study_session)
            session.commit()
            session.refresh(study_session)
            return study_session

    def list_sessions(
        self,
        type: Optional[str] = None,
        ref_name: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[StudySession]:
        with Session(self.engine) as session:
            query = session.query(StudySession)
            if type is not None:
                query = query.filter(StudySession.type == type)
            if ref_name is not None:
                query = query.filter(StudySession.ref_name == ref_name)
            if start_date is not None:
                query = query.filter(StudySession.date >= start_date)
            if end_date is not None:
                query = query.filter(StudySession.date <= end_date)

            return query.all()

    def get_heatmap_data(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> dict[date, float]:
        with Session(self.engine) as session:
            query = session.query(
                StudySession.date,
                func.sum(StudySession.hours),
            ).group_by(StudySession.date)

            if start_date is not None:
                query = query.filter(StudySession.date >= start_date)
            if end_date is not None:
                query = query.filter(StudySession.date <= end_date)

            return {row[0]: row[1] for row in query.all()}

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
        with Session(self.engine) as session:
            cert = Cert(
                name=name,
                category=category,
                status=status,
                start_date=start_date,
                completed_date=completed_date,
                total_hours=total_hours,
                vendor_url=vendor_url,
            )
            session.add(cert)
            session.commit()
            session.refresh(cert)
            return cert

    def list_certs(
        self,
        name: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
    ) -> list[Cert]:
        with Session(self.engine) as session:
            query = session.query(Cert)
            if name is not None:
                query = query.filter(Cert.name == name)
            if category is not None:
                query = query.filter(Cert.category == category)
            if status is not None:
                query = query.filter(Cert.status == status)
            if start_date is not None:
                query = query.filter(Cert.start_date >= start_date)
            if completed_date is not None:
                query = query.filter(Cert.completed_date <= completed_date)

            return query.all()

    def list_completed_certs(
        self,
        category: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
    ) -> list[Cert]:
        with Session(self.engine) as session:
            query = session.query(Cert).filter(Cert.status == "completed")
            if category is not None:
                query = query.filter(Cert.category == category)
            if start_date is not None:
                query = query.filter(Cert.start_date >= start_date)
            if completed_date is not None:
                query = query.filter(Cert.completed_date <= completed_date)

            return query.all()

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
        with Session(self.engine) as session:
            cert = session.query(Cert).filter(Cert.id == id).first()

            if cert is None:
                raise ValueError(f"Cert with id {id} not found")

            if name is not None:
                cert.name = name
            if category is not None:
                cert.category = category
            if status is not None:
                cert.status = status
            if start_date is not None:
                cert.start_date = start_date
            if completed_date is not None:
                cert.completed_date = completed_date
            if vendor_url is not None:
                cert.vendor_url = vendor_url

            session.commit()
            session.refresh(cert)
            return cert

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
        with Session(self.engine) as session:
            project = Project(
                name=name,
                description=description,
                status=status,
                start_date=start_date,
                completed_date=completed_date,
                total_hours=total_hours,
                github_url=github_url,
            )
            session.add(project)
            session.commit()
            session.refresh(project)
            return project

    def list_projects(
        self,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
    ) -> list[Project]:
        with Session(self.engine) as session:
            query = session.query(Project)
            if status is not None:
                query = query.filter(Project.status == status)
            if start_date is not None:
                query = query.filter(Project.start_date >= start_date)
            if completed_date is not None:
                query = query.filter(Project.completed_date <= completed_date)

            return query.all()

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
        with Session(self.engine) as session:
            project = session.query(Project).filter(Project.id == id).first()

            if project is None:
                raise ValueError(f"Project with id {id} not found")

            if name is not None:
                project.name = name
            if description is not None:
                project.description = description
            if status is not None:
                project.status = status
            if start_date is not None:
                project.start_date = start_date
            if completed_date is not None:
                project.completed_date = completed_date
            if github_url is not None:
                project.github_url = github_url

            session.commit()
            session.refresh(project)
            return project

    def get_weekly_trends(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[dict[str, str | float]]:
        with Session(self.engine) as session:
            query = session.query(
                func.strftime("%Y-W%W", StudySession.date).label("week"),
                func.sum(StudySession.hours).label("hours")
            ).group_by(func.strftime("%Y-W%W", StudySession.date))

            if start_date is not None:
                query = query.filter(StudySession.date >= start_date)
            if end_date is not None:
                query = query.filter(StudySession.date <= end_date)

            return [{"week": row[0], "hours": row[1]} for row in query.all()]

    def get_hours_by_ref(
        self,
        ref_name: Optional[str] = None
    ) -> list[dict[str, str | float]]:
        with Session(self.engine) as session:
            query = session.query(
                StudySession.ref_name.label("ref_name"),
                StudySession.type.label("type"),
                func.sum(StudySession.hours).label("hours"),
            ).group_by(StudySession.ref_name, StudySession.type)

            if ref_name is not None:
                query = query.filter(StudySession.ref_name == ref_name)

            results = query.all()
            hours_by_ref = []
            for row in results:
                entry = {"ref_name": row[0], "type": row[1], "hours": row[2]}
                hours_by_ref.append(entry)

            return hours_by_ref