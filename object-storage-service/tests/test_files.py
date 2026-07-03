import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from io import BytesIO

@patch("app.routes.files.upload_file")
def test_upload_file_success(mock_upload, auth_client):
    mock_upload.return_value = {
        "message": "File uploaded successfully",
        "file_name": "507f1f77bcf86cd799439011/test.txt",
        "bucket": "user-files",
        "owner_id": "507f1f77bcf86cd799439011"
    }
    response = auth_client.post(
        "/files/upload",
        files={"file": ("test.txt", BytesIO(b"test file content"), "text/plain")}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "File uploaded successfully"
    assert data["owner_id"] == "507f1f77bcf86cd799439011"

def test_upload_file_unauthorized(client):
    response = client.post(
        "/files/upload",
        files={"file": ("test.txt", BytesIO(b"test file content"), "text/plain")}
    )
    assert response.status_code == 401

@patch("app.routes.files.list_files")
def test_list_files_success(mock_list, auth_client):
    mock_list.return_value = [
        {
            "file_name": "507f1f77bcf86cd799439011/test.txt",
            "size": 100,
            "last_modified": "2026-05-01T09:00:00",
            "owner_id": "507f1f77bcf86cd799439011"
        }
    ]
    response = auth_client.get("/files/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["file_name"] == "507f1f77bcf86cd799439011/test.txt"

@patch("app.routes.files.list_files")
def test_list_files_as_admin(mock_list, admin_client):
    mock_list.return_value = [
        {
            "file_name": "507f1f77bcf86cd799439011/test.txt",
            "size": 100,
            "last_modified": "2026-05-01T09:00:00",
            "owner_id": "507f1f77bcf86cd799439011"
        },
        {
            "file_name": "507f1f77bcf86cd799439012/report.pdf",
            "size": 200,
            "last_modified": "2026-05-01T09:00:00",
            "owner_id": "507f1f77bcf86cd799439012"
        }
    ]
    response = admin_client.get("/files/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 2

@patch("app.routes.files.download_file")
def test_download_file_success(mock_download, auth_client):
    fake_content = b"binary file content"
    mock_download.return_value = BytesIO(fake_content)
    response = auth_client.get("/files/download/test.txt")
    assert response.status_code == 200
    assert response.content == fake_content

@patch("app.routes.files.download_file")
def test_download_file_not_found(mock_download, auth_client):
    mock_download.side_effect = Exception("File not found")
    response = auth_client.get("/files/download/nonexistent.txt")
    assert response.status_code == 404
    assert response.json()["detail"] == "File not found"

@patch("app.routes.files.delete_file")
def test_delete_file_success(mock_delete, auth_client):
    mock_delete.return_value = {"message": "File deleted successfully"}
    response = auth_client.delete("/files/test.txt")
    assert response.status_code == 200
    assert response.json()["message"] == "File deleted successfully"

@patch("app.routes.files.delete_file")
def test_delete_file_not_found(mock_delete, auth_client):
    mock_delete.side_effect = Exception("File not found")
    response = auth_client.delete("/files/nonexistent.txt")
    assert response.status_code == 404
    assert response.json()["detail"] == "File not found"

def test_delete_file_unauthorized(client):
    response = client.delete("/files/test.txt")
    assert response.status_code == 401