import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.dependencies.auth import get_current_user, require_admin

def fake_regular_user():
    return {
        "_id": "507f1f77bcf86cd799439011",
        "email": "user@test.com",
        "full_name": "Test User",
        "role": "user",
        "is_active": True
    }

def fake_admin_user():
    return {
        "_id": "507f1f77bcf86cd799439012",
        "email": "admin@test.com",
        "full_name": "Admin User",
        "role": "admin",
        "is_active": True
    }

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

@pytest.fixture
def auth_client():
    app.dependency_overrides[get_current_user] = fake_regular_user
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

@pytest.fixture
def admin_client():
    app.dependency_overrides[get_current_user] = fake_admin_user
    app.dependency_overrides[require_admin] = fake_admin_user
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()