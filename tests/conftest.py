from __future__ import annotations

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "api" / "fastapi"))

os.environ.setdefault("AZURE_TENANT_ID", "test")
os.environ.setdefault("AZURE_CLIENT_ID", "test")
os.environ.setdefault("AZURE_CLIENT_SECRET", "test")

import pytest
from app.db.sqlite import SQLiteRepository

from httpx import AsyncClient, ASGITransport
from app.auth import require_auth
from app.main import create_app

@pytest.fixture
def repo():
    """Create an in-memory SQLite database for each test."""
    return SQLiteRepository(db_url="sqlite:///:memory:")

@pytest.fixture
def app(tmp_path):
    """Create a FastAPI app with SQLite and auth disabled."""
    db_file = str(tmp_path/ "test.db")
    os.environ["DB_PATH"] = db_file
    test_app = create_app()
    test_app.dependency_overrides[require_auth] = lambda: None
    return test_app

@pytest.fixture
async def client(app):
    """Async HTTP client for testing API endpoints."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c