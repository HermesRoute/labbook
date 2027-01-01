from __future__ import annotations

import pytest
from datetime import date

def test_add_cert(repo):
    result = repo.add_cert(
        name="RHCSA",
        category="non-ruckus",
        status="planned",
        start_date=date(2027, 1, 1),
    )

    assert result.id is not None
    assert result.name == "RHCSA"
    assert result.category == "non-ruckus"
    assert result.status == "planned"
    assert result.start_date == date(2027, 1, 1)
    assert result.total_hours == 0.0
    assert result.completed_date is None
    assert result.vendor_url is None

def test_list_certs(repo):
    cert_1 = repo.add_cert(
        name="RHCSA",
        category="non-ruckus",
        status="planned",
        start_date=date(2027, 1, 1),
    )

    cert_2 = repo.add_cert(
        name="RASZA",
        category="ruckus",
        status="planned",
        start_date=date(2027, 1, 2),
    )

    result = repo.list_certs()

    assert len(result) == 2

def test_update_cert_status(repo):
    cert = repo.add_cert(
        name="RHCSA",
        category="non-ruckus",
        status="planned",
        start_date=date(2027, 1, 1),
    )

    cert_updated = repo.update_cert(id=cert.id, status="active")

    assert cert_updated.status == "active"

def test_list_completed_certs(repo):
    cert_1 = repo.add_cert(
        name="RHCSA",
        category="non-ruckus",
        status="planned",
        start_date=date(2027, 1, 1),
    )

    cert_2 = repo.add_cert(
        name="RASZA",
        category="ruckus",
        status="completed",
        start_date=date(2027, 1, 2),
    )

    result = repo.list_completed_certs()

    assert len(result) == 1
    assert result[0].name == "RASZA"