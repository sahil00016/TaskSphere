import json
import uuid
from typing import Dict
import sqlite3

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.db.crud.user import user as crud_user
from app.schemas.user import UserCreate
from app.main import app
from app.db.session import Base

# Create a shared in-memory SQLite database connection
sqlite_connection = sqlite3.connect('file:memdb_auth?mode=memory&cache=shared', 
                                    uri=True, 
                                    check_same_thread=False)

@pytest.fixture(scope="session")
def test_engine():
    """Create a SQLite in-memory database engine for testing."""
    # Use SQLite in-memory database for testing with the shared connection
    from sqlalchemy.pool import StaticPool
    engine = create_engine(
        "sqlite://",
        creator=lambda: sqlite_connection,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    
    # Import all models to ensure they're registered with Base.metadata
    from app.db.models.user import User
    from app.db.models.organization import Organization
    from app.db.models.workflow import Workflow
    from app.db.models.task import Task
    from app.db.models.log import WorkflowLog, TaskLog
    
    # Create all tables in the test database
    Base.metadata.create_all(engine)
    
    yield engine
    
    # Close the connection after all tests
    sqlite_connection.close()

@pytest.fixture
def db(test_engine):
    """Create a test database session."""
    # Create test session
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def client(db):
    """Return a test client for the API with database session."""
    from app.db.session import get_db
    
    app.dependency_overrides = {}  # Clear any previous overrides
    
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides = {}  # Clear overrides after test


@pytest.fixture
def test_user_dict():
    """Return a test user data dictionary."""
    return {
        "email": "test@example.com",
        "password": "password123",
        "name": "Test User",
    }


@pytest.fixture
def test_user(db: Session, test_user_dict):
    """Create a test user in the database."""
    # Ensure we have an organization for the user
    from app.db.models.organization import Organization
    import uuid
    
    # Create a default organization for testing
    org = Organization(
        id=uuid.uuid4(),
        name="Test Organization",
        description="Test organization for auth tests",
    )
    db.add(org)
    db.commit()
    db.refresh(org)
    
    db_obj = crud_user.get_by_email(db, email=test_user_dict["email"])
    if db_obj:
        # User already exists
        return db_obj
    
    # Create new user
    user_in = UserCreate(**test_user_dict)
    db_obj = crud_user.create(db, obj_in=user_in)
    
    # Set the organization ID
    db_obj.org_id = org.id
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    
    return db_obj


@pytest.fixture
def auth_headers(client, test_user_dict) -> Dict[str, str]:
    """Get authentication headers for the test user."""
    # Log in and get token
    login_data = {
        "username": test_user_dict["email"],  # OAuth2 uses username field
        "password": test_user_dict["password"],
    }
    r = client.post(f"/auth/login", data=login_data)
    tokens = r.json()
    access_token = tokens["access_token"]
    return {"Authorization": f"Bearer {access_token}"}


def test_register_user(client, test_user_dict):
    """Test registering a new user."""
    # Generate a unique email to avoid conflicts
    unique_email = f"test-{uuid.uuid4()}@example.com"
    test_user_dict["email"] = unique_email
    
    response = client.post(
        f"/auth/register",
        json=test_user_dict,
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == unique_email
    assert data["name"] == test_user_dict["name"]
    assert "id" in data
    
    # Try to register the same user again (should fail)
    response = client.post(
        f"/auth/register",
        json=test_user_dict,
    )
    assert response.status_code == 400


def test_login_user(client, test_user_dict, test_user):
    """Test user login."""
    login_data = {
        "username": test_user_dict["email"],  # OAuth2 uses username field
        "password": test_user_dict["password"],
    }
    
    response = client.post(f"/auth/login", data=login_data)
    assert response.status_code == 200
    
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_get_current_user(client, test_user, auth_headers):
    """Test getting the current user profile."""
    response = client.get(f"/auth/me", headers=auth_headers)
    assert response.status_code == 200
    
    data = response.json()
    assert data["email"] == test_user.email
    assert data["name"] == test_user.name
    assert str(data["id"]) == str(test_user.id)


def test_logout(client, auth_headers):
    """Test user logout."""
    response = client.post(f"/auth/logout", headers=auth_headers)
    assert response.status_code == 200
    assert "message" in response.json()