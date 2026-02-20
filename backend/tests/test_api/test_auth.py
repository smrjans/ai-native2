"""
Tests for authentication API endpoints.
"""

import pytest
from fastapi.testclient import TestClient


def test_login_success(client: TestClient):
    """Test successful user login."""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "agent@helpdeskpro.com",
            "password": "password"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["email"] == "agent@helpdeskpro.com"
    assert "user_id" in data


def test_login_invalid_credentials(client: TestClient):
    """Test login with invalid credentials."""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "agent@helpdeskpro.com",
            "password": "wrong_password"
        }
    )
    
    assert response.status_code == 401
    data = response.json()
    assert "Invalid email or password" in data["detail"]


def test_register_success(client: TestClient):
    """Test successful user registration."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "newuser@helpdeskpro.com",
            "password": "password123",
            "name": "New User"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "newuser@helpdeskpro.com"
    assert data["name"] == "New User"
    assert data["role"] == "agent"


def test_register_existing_user(client: TestClient):
    """Test registration with existing email."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "agent@helpdeskpro.com",
            "password": "password123",
            "name": "Existing User"
        }
    )
    
    assert response.status_code == 400
    data = response.json()
    assert "User already exists" in data["detail"]


def test_get_current_user(client: TestClient):
    """Test getting current user information."""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "agent@helpdeskpro.com",
            "password": "password"
        }
    )
    
    token = login_response.json()["access_token"]
    
    # Get current user info
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "agent@helpdeskpro.com"
    assert data["role"] == "agent"


def test_get_current_user_unauthorized(client: TestClient):
    """Test getting current user without authentication."""
    response = client.get("/api/v1/auth/me")
    
    assert response.status_code == 401


def test_logout(client: TestClient):
    """Test user logout."""
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "agent@helpdeskpro.com",
            "password": "password"
        }
    )
    
    token = login_response.json()["access_token"]
    
    # Logout
    response = client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Successfully logged out"










