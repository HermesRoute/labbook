from __future__ import annotations

import pytest
from datetime import date

def test_add_project(repo):
    project = repo.add_project(
        name="labbook",
        description="test project",
        start_date=date(2027, 1, 1),
    )

    assert project.id is not None
    assert project.name == "labbook"
    assert project.description == "test project"
    assert project.start_date == date(2027, 1, 1)
    assert project.status == "active"
    assert project.completed_date is None
    assert project.total_hours == 0.0
    assert project.github_url is None

def test_list_projects(repo):
    project_1 = repo.add_project(
        name="labbook",
        description="test project",
        start_date=date(2027, 1, 1),
    )

    project_2 = repo.add_project(
        name="labbing",
        description="test project 2",
        start_date=date(2027, 1, 1),
    )

    result = repo.list_projects()

    assert len(result) == 2

def test_update_project_status(repo):
    project_1 = repo.add_project(
        name="labbook",
        description="test project",
        start_date=date(2027, 1, 1),
    )

    project_2 = repo.add_project(
        name="labbing",
        description="test project 2",
        start_date=date(2027, 1, 1),
    )

    project_1_updated = repo.update_project(id=project_1.id, status="paused")

    assert project_1_updated.status == "paused"
    assert project_2.status == "active"

def test_list_projects_filter_by_status(repo):
    project_1 = repo.add_project(
        name="labbook",
        description="test project",
        status="active",
        start_date=date(2027, 1, 1),
    )

    project_2 = repo.add_project(
        name="labbing",
        description="test project 2",
        status="paused",
        start_date=date(2027, 1, 1),
    )

    project_3 = repo.add_project(
        name="cli-tool",
        description="test project 3",
        status="active",
        start_date=date(2027, 1, 1),
    )

    result = repo.list_projects(status="active")

    assert len(result) == 2