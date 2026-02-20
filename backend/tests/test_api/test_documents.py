"""
Tests for document management API endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from io import BytesIO


def test_upload_document_success(client: TestClient):
    """Test successful document upload."""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "agent@helpdeskpro.com",
            "password": "password"
        }
    )
    token = login_response.json()["access_token"]
    
    # Create a mock PDF file
    file_content = b"Mock PDF content"
    files = {"file": ("test.pdf", BytesIO(file_content), "application/pdf")}
    data = {"title": "Test Document", "description": "A test document"}
    
    response = client.post(
        "/api/v1/documents/upload",
        headers={"Authorization": f"Bearer {token}"},
        files=files,
        data=data
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["file_name"] == "test.pdf"
    assert data["file_type"] == "PDF"
    assert data["status"] == "processing"
    assert "id" in data


def test_upload_document_invalid_type(client: TestClient):
    """Test document upload with invalid file type."""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "agent@helpdeskpro.com",
            "password": "password"
        }
    )
    token = login_response.json()["access_token"]
    
    # Create a mock file with invalid type
    file_content = b"Mock content"
    files = {"file": ("test.txt", BytesIO(file_content), "text/plain")}
    data = {"title": "Test Document"}
    
    response = client.post(
        "/api/v1/documents/upload",
        headers={"Authorization": f"Bearer {token}"},
        files=files,
        data=data
    )
    
    assert response.status_code == 400
    data = response.json()
    assert "File type" in data["error"]["message"]


def test_upload_document_unauthorized(client: TestClient):
    """Test document upload without authentication."""
    file_content = b"Mock PDF content"
    files = {"file": ("test.pdf", BytesIO(file_content), "application/pdf")}
    data = {"title": "Test Document"}
    
    response = client.post(
        "/api/v1/documents/upload",
        files=files,
        data=data
    )
    
    assert response.status_code == 401


def test_list_documents(client: TestClient):
    """Test listing documents."""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "agent@helpdeskpro.com",
            "password": "password"
        }
    )
    token = login_response.json()["access_token"]
    
    response = client.get(
        "/api/v1/documents/",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "documents" in data
    assert "total" in data
    assert "page" in data
    assert "limit" in data


def test_get_document_not_found(client: TestClient):
    """Test getting non-existent document."""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "agent@helpdeskpro.com",
            "password": "password"
        }
    )
    token = login_response.json()["access_token"]
    
    response = client.get(
        "/api/v1/documents/non-existent-id",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 404
    data = response.json()
    assert "not found" in data["error"]["message"]


def test_get_document_status(client: TestClient):
    """Test getting document status."""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "agent@helpdeskpro.com",
            "password": "password"
        }
    )
    token = login_response.json()["access_token"]
    
    # First upload a document
    file_content = b"Mock PDF content"
    files = {"file": ("test.pdf", BytesIO(file_content), "application/pdf")}
    data = {"title": "Test Document"}
    
    upload_response = client.post(
        "/api/v1/documents/upload",
        headers={"Authorization": f"Bearer {token}"},
        files=files,
        data=data
    )
    document_id = upload_response.json()["id"]
    
    # Get document status
    response = client.get(
        f"/api/v1/documents/{document_id}/status",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["document_id"] == document_id
    assert "status" in data
    assert "progress" in data










