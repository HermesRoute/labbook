from __future__ import annotations

import os
import uuid
from datetime import date, datetime
from typing import Optional

from azure.cosmos import CosmosClient
from app.db.base import Repository

class CosmosDBRepository(Repository):
    def __init__(self) -> None:
        endpoint = os.environ["COSMOS_ENDPOINT"]
        key = os.environ["COSMOS_KEY"]

        client = CosmosClient(endpoint, credential=key)
        database = client.get_database_client("labbook")

        self.sessions = database.get_container_client("sessions")
        self.certs = database.get_container_client("certs")
        self.projects = database.get_container_client("projects")

    def add_session(
        self,
        date: date,
        hours: float,
        type: str,
        ref_name: str,
        notes: Optional[str] = None,
    ) -> dict:
        doc = {
            "id": str(uuid.uuid4()),
            "date": str(date),
            "hours": hours,
            "type": type,
            "ref_name": ref_name,
            "notes": notes,
            "created_at": datetime.now().isoformat(),
        }
        self.sessions.create_item(body=doc)
        return doc

    def list_sessions(
        self,
        type: Optional[str] = None,
        ref_name: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[dict]:
        conditions = []
        params = []

        if type:
            conditions.append("c.type = @type")
            params.append(
                {
                    "name": "@type",
                    "value": type
                }
            )
        if ref_name:
            conditions.append("c.ref_name = @ref_name")
            params.append(
                {
                    "name": "@ref_name",
                    "value": ref_name,
                }
            )
        if start_date:
            conditions.append("c.date >= @start_date")
            params.append(
                {
                    "name": "@start_date",
                    "value": str(start_date),
                }
            )
        if end_date:
            conditions.append("c.date <= @end_date")
            params.append(
                {
                    "name": "@end_date",
                    "value": str(end_date),
                }
            )

        where = " AND ".join(conditions)
        query = f"SELECT * FROM c WHERE {where}" if where else "SELECT * FROM c"

        items = self.sessions.query_items(
            query=query,
            parameters=params,
            enable_cross_partition_query=True,
        )

        return list(items)

    def get_heatmap_data(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> dict[date, float]:
        conditions = []
        params = []

        if start_date:
            conditions.append("c.date >= @start_date")
            params.append(
                {
                    "name": "@start_date",
                    "value": str(start_date),
                }
            )
        if end_date:
            conditions.append("c.date <= @end_date")
            params.append(
                {
                    "name": "@end_date",
                    "value": str(end_date),
                }
            )

        where = " AND ".join(conditions)
        query = f"SELECT * FROM c WHERE {where}" if where else "SELECT * FROM c"

        items = self.sessions.query_items(
            query=query,
            parameters=params,
            enable_cross_partition_query=True,
        )

        result = {}
        for item in items:
            day = item["date"]
            result[day] = result.get(day, 0.0) + item["hours"] 
        return result

    def add_cert(
        self,
        name: str,
        category: str,
        status: Optional[str] = "planned",
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
        total_hours: float = 0.0,
        vendor_url: Optional[str] = None,
    ) -> dict:
        doc = {
            "id": str(uuid.uuid4()),
            "name": name,
            "category": category,
            "status": status,
            "start_date": str(start_date) if start_date else None,
            "completed_date": str(completed_date) if completed_date else None,
            "total_hours": total_hours,
            "vendor_url": vendor_url,
        }
        self.certs.create_item(body=doc)
        return doc

    def list_certs(
        self,
        name: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
    ) -> list[dict]:
        conditions = []
        params = []

        if name:
            conditions.append("c.name = @name")
            params.append(
                {
                    "name": "@name",
                    "value": name,
                }
            )
        if category:
            conditions.append("c.category = @category")
            params.append(
                {
                    "name": "@category",
                    "value": category,
                }
            )
        if status:
            conditions.append("c.status = @status")
            params.append(
                {
                    "name": "@status",
                    "value": status,
                }
            )
        if start_date:
            conditions.append("c.start_date = @start_date")
            params.append(
                {
                    "name": "@start_date",
                    "value": str(start_date),
                }
            )
        if completed_date:
            conditions.append("c.completed_date = @completed_date")
            params.append(
                {
                    "name": "@completed_date",
                    "value": str(completed_date),
                }
            )

        where = " AND ".join(conditions)
        query = f"SELECT * FROM c WHERE {where}" if where else "SELECT * FROM c"

        items = self.certs.query_items(
            query=query,
            parameters=params,
            enable_cross_partition_query=True,
        )
        return list(items)

    def list_completed_certs(
        self,
        category: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
    ) -> list[dict]:
        conditions = []
        params = []

        if category:
            conditions.append("c.category = @category")
            params.append(
                {
                    "name": "@category",
                    "value": category,
                }
            )
        if start_date:
            conditions.append("c.start_date = @start_date")
            params.append(
                {
                    "name": "@start_date",
                    "value": str(start_date),
                }
            )
        if completed_date:
            conditions.append("c.completed_date = @completed_date")
            params.append(
                {
                    "name": "@completed_date",
                    "value": str(completed_date),
                }
            )

        where = " AND ".join(conditions)
        query = f"SELECT * FROM c WHERE c.status = 'completed' AND {where}" if where else "SELECT * FROM c WHERE c.status = 'completed'"

        items = self.certs.query_items(
            query=query,
            parameters=params,
            enable_cross_partition_query=False,
        )

        return list(items)

    def update_cert(
        self,
        id: str,
        name: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
        vendor_url: Optional[str] = None,
    ) -> dict:
        query = "SELECT * FROM c WHERE c.id = @id"
        items = list(self.certs.query_items(
            query=query,
            parameters=[
                {
                    "name": "@id",
                    "value": id,
                }
            ],
            enable_cross_partition_query=True,
        ))
        doc = items[0]
        old_status = doc["status"]

        if name is not None:
            doc["name"] = name
        if category is not None:
            doc["category"] = category
        if status is not None:
            doc["status"] = status
        if start_date is not None:
            doc["start_date"] = str(start_date)
        if completed_date is not None:
            doc["completed_date"] = str(completed_date)
        if vendor_url is not None:
            doc["vendor_url"] = vendor_url

        if status is not None and status != old_status:
            self.certs.delete_item(item=id, partition_key=old_status)

        self.certs.upsert_item(body=doc)
        return doc

    def add_project(
        self,
        name: str,
        description: str,
        status: Optional[str] = "active",
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
        total_hours: float = 0.0,
        github_url: Optional[str] = None, 
    ) -> dict:
        doc = {
            "id": str(uuid.uuid4()),
            "name": name,
            "description": description,
            "status": status,
            "start_date": str(start_date) if start_date else None,
            "completed_date": str(completed_date) if completed_date else None,
            "total_hours": total_hours,
            "github_url": github_url,
        }
        self.projects.create_item(body=doc)
        return doc

    def list_projects(
        self,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
    ) -> list[dict]:
        conditions = []
        params = []

        if status:
            conditions.append("c.status = @status")
            params.append(
                {
                    "name": "@status",
                    "value": status,
                }
            )
        if start_date:
            conditions.append("c.start_date = @start_date")
            params.append(
                {
                    "name": "@start_date",
                    "value": str(start_date),
                }
            )
        if completed_date:
            conditions.append("c.completed_date = @completed_date")
            params.append(
                {
                    "name": "@completed_date",
                    "value": str(completed_date),
                }
            )

        where = " AND ".join(conditions)
        query = f"SELECT * FROM c WHERE {where}" if where else "SELECT * FROM c"

        items = self.projects.query_items(
            query=query,
            parameters=params,
            enable_cross_partition_query=True,
        )

        return list(items)

    def update_project(
        self,
        id: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[str] = None,
        start_date: Optional[date] = None,
        completed_date: Optional[date] = None,
        github_url: Optional[str] = None,
    ) -> dict:
        query = "SELECT * FROM c WHERE c.id = @id"
        items = list(self.projects.query_items(
            query=query,
            parameters=[
                {
                    "name": "@id",
                    "value": id,
                }
            ],
            enable_cross_partition_query=True,
        ))
        doc = items[0]
        old_status = doc["status"]

        if name is not None:
            doc["name"] = name
        if description is not None:
            doc["description"] = description
        if status is not None:
            doc["status"] = status
        if start_date is not None:
            doc["start_date"] = str(start_date)
        if completed_date is not None:
            doc["completed_date"] = str(completed_date)
        if github_url is not None:
            doc["github_url"] = github_url

        if status is not None and status != old_status:
            self.projects.delete_item(item=id, partition_key=old_status)

        self.projects.upsert_item(body=doc)
        return doc

    def get_weekly_trends(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[dict[str, str | float]]:
        conditions = []
        params = []

        if start_date:
            conditions.append("c.date >= @start_date")
            params.append(
                {
                    "name": "@start_date",
                    "value": str(start_date),
                }
            )
        if end_date:
            conditions.append("c.date <= @end_date")
            params.append(
                {
                    "name": "@end_date",
                    "value": str(end_date),
                }
            )

        where = " AND ".join(conditions)
        query = f"SELECT * FROM c WHERE {where}" if where else "SELECT * FROM c"

        items = list(self.sessions.query_items(
            query=query,
            parameters=params,
            enable_cross_partition_query=True,
        ))

        result = {}
        for item in items:
            d = date.fromisoformat(item["date"])
            iso = d.isocalendar()
            week_key = f"{iso[0]}-W{iso[1]:02d}"
            result[week_key] = result.get(week_key, 0.0) + item["hours"]

        return sorted(
           [{"week": week, "hours": hours} for week, hours in result.items()],
           key=lambda x: x["week"],
        )

    def get_hours_by_ref(
        self,
        ref_name: Optional[str] = None
    ) -> list[dict[str, str | float]]:
        if ref_name:
            query = f"SELECT * FROM c where c.ref_name = @ref_name"
            params = [{"name": "@ref_name", "value": ref_name}]
        else:
            query = f"SELECT * FROM c"
            params = []

        items = self.sessions.query_items(
            query=query,
            parameters=params,
            enable_cross_partition_query=True
        )

        result = {}
        for item in items:
            name = item["ref_name"]
            result[name] = result.get(name, 0.0) + item["hours"]

        return [{"ref_name": name, "hours": hours} for name, hours in result.items()]