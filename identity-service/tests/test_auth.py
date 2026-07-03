import pytest
from unittest.mock import patch, MagicMock, AsyncMock

def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "identity-service"}


@patch("app.routes.auth.users_collection")
def test_register_success(mock_collection, client):
    mock_collection.find_one = AsyncMock(return_value=None)
    mock_collection.insert_one = AsyncMock(return_value=MagicMock(inserted_id="507f1f77bcf86cd799439011"))
    
    response = client.post("/auth/register", json={
        "email": "newuser@test.com",
        "password": "password123",
        "full_name": "New User"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "newuser@test.com"
    assert data["role"] == "user"


@patch("app.routes.auth.users_collection")
def test_register_duplicate_email(mock_collection, client):
    mock_collection.find_one = AsyncMock(return_value={
        "_id": "507f1f77bcf86cd799439011",
        "email": "existing@test.com",
        "full_name": "Existing User",
        "role": "user",
        "is_active": True
    })
    
    response = client.post("/auth/register", json={
        "email": "existing@test.com",
        "password": "password123",
        "full_name": "New User"
    })
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"


@patch("app.routes.auth.users_collection")
@patch("app.routes.auth.verify_password")
def test_login_success(mock_verify, mock_collection, client):
    mock_collection.find_one = AsyncMock(return_value={
        "_id": "507f1f77bcf86cd799439011",
        "email": "user@test.com",
        "full_name": "Test User",
        "hashed_password": "fakehashedpassword",
        "role": "user",
        "is_active": True
    })
    mock_verify.return_value = True

    response = client.post("/auth/login", data={
        "username": "user@test.com",
        "password": "password123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


@patch("app.routes.auth.users_collection")
@patch("app.routes.auth.verify_password")
def test_login_wrong_password(mock_verify, mock_collection, client):
    mock_collection.find_one = AsyncMock(return_value={
        "_id": "507f1f77bcf86cd799439011",
        "email": "user@test.com",
        "full_name": "Test User",
        "hashed_password": "fakehashedpassword",
        "role": "user",
        "is_active": True
    })
    mock_verify.return_value = False

    response = client.post("/auth/login", data={
        "username": "user@test.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


@patch("app.routes.auth.users_collection")
@patch("app.routes.auth.verify_password")
def test_login_deactivated_user(mock_verify, mock_collection, client):
    mock_collection.find_one = AsyncMock(return_value={
        "_id": "507f1f77bcf86cd799439011",
        "email": "blocked@test.com",
        "full_name": "Test User",
        "hashed_password": "fakehashedpassword",
        "role": "user",
        "is_active": False
    })
    mock_verify.return_value = True

    response = client.post("/auth/login", data={
        "username": "blocked@test.com",
        "password": "correctpassword"
    })
    assert response.status_code == 403
    assert response.json()["detail"] == "Account is deactivated"


def test_verify_token_success(auth_client):
    response = auth_client.get("/auth/verify")
    assert response.status_code == 200
    data = response.json()
    assert "user_id" in data
    assert "role" in data
    assert "is_active" in data

def test_verify_token_unauthorized(client):
    response = client.get("/auth/verify")
    assert response.status_code == 401