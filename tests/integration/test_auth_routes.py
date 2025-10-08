import pytest
from fastapi.testclient import TestClient


def test_register_user(client):
    """
    Test registering a new user.
    """
    # Register a new user
    response = client.post(
        "/auth/register",
        json={
            "email": "newuser@example.com",
            "name": "New User",
            "password": "password"
        }
    )
    
    # Check response
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["name"] == "New User"
    assert "id" in data
    assert "password" not in data
    assert "password_hash" not in data


def test_register_user_duplicate_email(client, test_user):
    """
    Test registering a user with a duplicate email.
    """
    # Try to register with an existing email
    response = client.post(
        "/auth/register",
        json={
            "email": test_user.email,
            "name": "Duplicate User",
            "password": "password"
        }
    )
    
    # Should fail
    assert response.status_code == 400
    assert "Email already registered" in response.json()["detail"]


def test_login_user(client, test_user):
    """
    Test user login.
    """
    # Login
    response = client.post(
        "/auth/login",
        data={
            "username": test_user.email,
            "password": "password"
        }
    )
    
    # Check response
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_user_wrong_password(client, test_user):
    """
    Test login with wrong password.
    """
    # Try to login with wrong password
    response = client.post(
        "/auth/login",
        data={
            "username": test_user.email,
            "password": "wrong_password"
        }
    )
    
    # Should fail
    assert response.status_code == 401
    assert "Incorrect email or password" in response.json()["detail"]


def test_login_user_nonexistent(client):
    """
    Test login with nonexistent user.
    """
    # Try to login with nonexistent user
    response = client.post(
        "/auth/login",
        data={
            "username": "nonexistent@example.com",
            "password": "password"
        }
    )
    
    # Should fail
    assert response.status_code == 401
    assert "Incorrect email or password" in response.json()["detail"]