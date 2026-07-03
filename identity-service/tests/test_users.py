import pytest
from unittest.mock import patch, MagicMock, AsyncMock

def test_get_me_success(auth_client):
    response = auth_client.get("/users/me")
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "user@test.com"
    assert data["role"] == "user"

def test_get_me_unauthorized(client):
    response = client.get("/users/me")
    assert response.status_code == 401

@patch("app.routes.users.get_all_users")
def test_list_users_as_admin(mock_get_all_users, admin_client):
    mock_get_all_users.return_value = [
        {
            "_id": "507f1f77bcf86cd799439011",
            "email": "user@test.com",
            "full_name": "Test User",
            "role": "user",
            "is_active": True
        }
    ]
    response = admin_client.get("/users/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["email"] == "user@test.com"

def test_list_users_as_regular_user(auth_client):
    response = auth_client.get("/users/")
    assert response.status_code == 403
    data = response.json()
    assert data["detail"] == "Admin access required"

@patch("app.routes.users.users_collection")
def test_change_role_success(mock_collection, admin_client):
    mock_collection.update_one = AsyncMock(return_value=MagicMock(matched_count=1))

    response = admin_client.patch(
        "/users/507f1f77bcf86cd799439011/role",
        params={"role": "admin"}
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Role updated to admin"

@patch("app.routes.users.users_collection")
def test_change_role_user_not_found(mock_collection, admin_client):
    mock_collection.update_one = AsyncMock(return_value=MagicMock(matched_count=0))

    response = admin_client.patch(
        "/users/507f1f77bcf86cd799439011/role",
        params={"role": "admin"}
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"

@patch("app.routes.users.users_collection")
def test_deactivate_user_success(mock_collection, admin_client):
    mock_collection.update_one = AsyncMock(return_value=MagicMock(matched_count=1))

    response = admin_client.delete("/users/507f1f77bcf86cd799439011")
    assert response.status_code == 200
    assert response.json()["message"] == "User deactivated successfully"

@patch("app.routes.users.users_collection")
def test_deactivate_user_not_found(mock_collection, admin_client):
    mock_collection.update_one = AsyncMock(return_value=MagicMock(matched_count=0))

    response = admin_client.delete("/users/507f1f77bcf86cd799439011")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"