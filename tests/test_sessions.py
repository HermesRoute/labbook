from __future__ import annotations

import pytest
from datetime import date

def test_add_session(repo):
    result = repo.add_session(
        date=date(2027, 1, 1),
        hours=2.5,
        type="cert",
        ref_name="RHCSA",
        notes="Chapter 1",
    )

    assert result.date == date(2027, 1, 1)
    assert result.hours == 2.5
    assert result.type == "cert"
    assert result.ref_name == "RHCSA"
    assert result.notes == "Chapter 1"
    assert result.id is not None
    assert result.created_at is not None

def test_list_sessions(repo):
    session_1 = repo.add_session(
        date=date(2027, 1, 1),
        hours=2.5,
        type="cert",
        ref_name="RHCSA",
        notes="Chapter 1",
    )

    session_2 = repo.add_session(
        date=date(2027, 1, 1),
        hours=2.5,
        type="cert",
        ref_name="RHCSA",
        notes="Chapter 2",
    )

    result = repo.list_sessions()

    assert len(result) == 2

def test_list_sessions_filter_by_type(repo):
    session_cert = repo.add_session(
        date=date(2027, 1, 1),
        hours=2.5,
        type="cert",
        ref_name="RHCSA",
        notes="Chapter 1",
    )

    session_project = repo.add_session(
        date=date(2027, 1, 1),
        hours=2.5,
        type="project",
        ref_name="labbook",
        notes="tests",
    )

    result = repo.list_sessions(type="cert")

    assert len(result) == 1
    assert result[0].type == "cert"

def test_get_heatmap_data(repo):
    session_cert_1 = repo.add_session(
        date=date(2027, 1, 1),
        hours=2.5,
        type="cert",
        ref_name="RHCSA",
        notes="Chapter 1",
    )

    session_cert_2 = repo.add_session(
        date=date(2027, 1, 2),
        hours=2.5,
        type="cert",
        ref_name="RHCSA",
        notes="Chapter 2",
    )

    session_project = repo.add_session(
        date=date(2027, 1, 1),
        hours=2.5,
        type="project",
        ref_name="labbook",
        notes="tests",
    )

    result = repo.get_heatmap_data()

    assert result[date(2027, 1, 1)] == 5.0
    assert result[date(2027, 1, 2)] == 2.5