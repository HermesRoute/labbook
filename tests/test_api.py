from __future__ import annotations

import pytest
from datetime import date

async def test_health(client):
    response = await client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

async def test_add_session(client):
    response = await client.post(
        "/api/sessions",
        json={
            "date": "2027-01-01",
            "hours": 2.5,
            "type": "cert",
            "ref_name": "RHCSA",
            "notes": "Chapter 1",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["ref_name"] == "RHCSA"
    assert data["hours"] == 2.5
    assert data["id"] is not None

async def test_list_sessions(client):
    create_response_1 = await client.post(
        "/api/sessions",
        json={
            "date": "2027-01-01",
            "hours": 2.5,
            "type": "cert",
            "ref_name": "RHCSA",
            "notes": "Chapter 1",
        },
    )

    create_response_2 = await client.post(
        "/api/sessions",
        json={
            "date": "2027-01-01",
            "hours": 2.5,
            "type": "cert",
            "ref_name": "RHCSA",
            "notes": "Chapter 2",
        },
    )

    request_response = await client.get("/api/sessions")

    assert request_response.status_code == 200
    data = request_response.json()
    assert len(data) == 2
    assert data[0]["ref_name"] == "RHCSA"

async def test_add_cert(client):
    response = await client.post(
        "/api/certs",
        json={
            "name": "RHCSA",
            "category": "non-ruckus",
            "start_date": "2027-01-01",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "RHCSA"
    assert data["id"] is not None
    assert data["status"] == "planned"

async def test_list_certs(client):
    create_response_1 = await client.post(
        "/api/certs",
        json={
            "name": "RHCSA",
            "category": "non-ruckus",
            "start_date": "2027-01-01",
        },
    )

    create_response_2 = await client.post(
        "/api/certs",
        json={
            "name": "AZ802",
            "category": "non-ruckus",
            "start_date": "2027-01-01",
        },
    )

    get_response = await client.get("/api/certs")

    assert get_response.status_code == 200
    data = get_response.json()
    assert len(data) == 2
    assert data[0]["name"] == "RHCSA"

async def test_update_cert(client):
    create_response = await client.post(
        "/api/certs",
        json={
            "name": "RHCSA",
            "category": "non-ruckus",
            "start_date": "2027-01-01",
        },
    )

    update_response = await client.patch(
        f"/api/certs/{create_response.json()['id']}",
        json={
            "status": "active",
        },
    )

    assert update_response.status_code == 200
    data = update_response.json()
    assert data["status"] == "active"

async def test_list_completed_certs(client):
    create_response_1 = await client.post(
        "/api/certs",
        json={
            "name": "RHCSA",
            "category": "non-ruckus",
            "start_date": "2027-01-01",
        },
    )

    create_response_2 = await client.post(
        "/api/certs",
        json={
            "name": "AZ802",
            "category": "non-ruckus",
            "start_date": "2027-01-01",
        },
    )

    update_response = await client.patch(
        f"/api/certs/{create_response_1.json()['id']}",
        json={
            "status": "completed",
        },
    )

    get_response = await client.get("/api/certs/completed")

    assert get_response.status_code == 200
    data = get_response.json()
    assert data[0]["name"] == "RHCSA"

async def test_add_project(client):
    response = await client.post(
        "/api/projects",
        json={
            "name": "labbook",
            "description": "test project",
            "start_date": "2027-01-01",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "labbook"

async def test_list_projects(client):
    create_response_1 = await client.post(
        "/api/projects",
        json={
            "name": "labbook",
            "description": "test project",
            "start_date": "2027-01-01",
        },
    )

    create_response_2 = await client.post(
        "/api/projects",
        json={
            "name": "labbing",
            "description": "test project",
            "start_date": "2027-01-01",
        },
    )

    get_response = await client.get("/api/projects")

    assert get_response.status_code == 200
    data = get_response.json()
    assert len(data) == 2
    assert data[0]["name"] == "labbook"

async def test_update_project(client):
    create_response = await client.post(
        "/api/projects",
        json={
            "name": "labbook",
            "description": "test project",
            "start_date": "2027-01-01",
        },
    )

    update_response = await client.patch(
        f"/api/projects/{create_response.json()['id']}",
        json={
            "status": "paused",
        },
    )

    assert update_response.status_code == 200
    data = update_response.json()
    assert data["name"] == "labbook"
    assert data["status"] == "paused"

async def test_get_heatmap_data(client):
    create_response_1 = await client.post(
        "/api/sessions",
        json={
            "date": "2027-01-01",
            "hours": 2.5,
            "type": "cert",
            "ref_name": "RHCSA",
            "notes": "Chapter 1",
        },
    )

    create_response_2 = await client.post(
        "/api/sessions",
        json={
            "date": "2027-01-01",
            "hours": 2.5,
            "type": "cert",
            "ref_name": "RHCSA",
            "notes": "Chapter 2",
        },
    )

    get_response = await client.get("/api/sessions/heatmap")

    assert get_response.status_code == 200
    data = get_response.json()
    assert data["2027-01-01"] == 5.0

async def test_get_weekly_trends(client):
    create_response_1 = await client.post(
        "/api/sessions",
        json={
            "date": "2027-01-01",
            "hours": 2.5,
            "type": "cert",
            "ref_name": "RHCSA",
            "notes": "Chapter 1",
        },
    )

    create_response_2 = await client.post(
        "/api/sessions",
        json={
            "date": "2027-01-07",
            "hours": 2.5,
            "type": "cert",
            "ref_name": "RHCSA",
            "notes": "Chapter 2",
        },
    )

    get_response = await client.get("/api/stats/trends")

    assert get_response.status_code == 200
    data = get_response.json()
    assert data[0]["week"] == "2027-W00"
    assert data[0]["hours"] == 2.5

async def test_get_hours_by_ref(client):
    create_response_1 = await client.post(
        "/api/sessions",
        json={
            "date": "2027-01-01",
            "hours": 2.5,
            "type": "cert",
            "ref_name": "RHCSA",
            "notes": "Chapter 1",
        },
    )

    create_response_2 = await client.post(
        "/api/sessions",
        json={
            "date": "2027-01-07",
            "hours": 3.5,
            "type": "cert",
            "ref_name": "AZ-802",
            "notes": "Chapter 1",
        },
    )

    get_response = await client.get(
        "/api/stats/hours_by_ref",
        params={
            "ref_name": "RHCSA",
        },
    )

    assert get_response.status_code == 200
    data = get_response.json()
    assert data[0]["ref_name"] == "RHCSA"
    assert data[0]["hours"] == 2.5