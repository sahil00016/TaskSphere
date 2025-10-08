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
from app.db.crud.workflow import workflow as crud_workflow
from app.schemas.user import UserCreate
from app.schemas.workflow import WorkflowCreate
from app.main import app
from app.db.session import Base

# Create a shared in-memory SQLite database connection
# This ensures all database connections share the same memory database
sqlite_connection = sqlite3.connect('file:memdb_workflow?mode=memory&cache=shared', 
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
    """
    Create a test database session.
    """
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
    
    app.dependency_overrides = {}


@pytest.fixture
def test_user(db: Session):
    """Create a test user in the database."""
    email = f"workflow-test-{uuid.uuid4()}@example.com"
    user_in = UserCreate(
        email=email,
        password="password123",
        name="Workflow Test User",
    )
    db_obj = crud_user.create(db, obj_in=user_in)
    return db_obj


@pytest.fixture
def auth_headers(client, test_user) -> Dict[str, str]:
    """Get authentication headers for the test user."""
    # Log in and get token
    login_data = {
        "username": test_user.email,  # OAuth2 uses username field
        "password": "password123",
    }
    r = client.post(f"/auth/login", data=login_data)
    tokens = r.json()
    access_token = tokens["access_token"]
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def test_workflow(db: Session, test_user):
    """Create a test workflow in the database."""
    # Ensure the test_user has an org_id, create a default one if needed
    from app.db.models.organization import Organization
    import uuid

    # If test_user doesn't have an org_id, create one
    if not test_user.org_id:
        # Create a default organization for testing
        org = Organization(
            id=uuid.uuid4(),
            name="Test Organization",
            description="Test organization for workflow tests",
        )
        db.add(org)
        db.commit()
        db.refresh(org)
        
        # Update the test user with this org_id
        test_user.org_id = org.id
        db.add(test_user)
        db.commit()
        db.refresh(test_user)
    
    workflow_in = WorkflowCreate(
        name="Test Workflow",
        description="Test workflow description",
        schedule="0 9 * * *",  # 9 AM every day
        is_active=True,
        org_id=test_user.org_id,
    )
    db_obj = crud_workflow.create_with_owner(
        db=db, obj_in=workflow_in, user_id=test_user.id
    )
    return db_obj


def test_create_workflow(client, auth_headers, test_user, db):
    """Test creating a new workflow."""
    # Ensure the test_user has an org_id, create a default one if needed
    from app.db.models.organization import Organization
    import uuid
    
    # If test_user doesn't have an org_id, create one
    if not test_user.org_id:
        # Create a default organization for testing
        org = Organization(
            id=uuid.uuid4(),
            name="Test Organization",
            description="Test organization for workflow tests",
        )
        db.add(org)
        db.commit()
        db.refresh(org)
        
        # Update the test user with this org_id
        test_user.org_id = org.id
        db.add(test_user)
        db.commit()
        db.refresh(test_user)
    
    workflow_data = {
        "name": "New Test Workflow",
        "description": "Test workflow created through API",
        "schedule": "0 10 * * *",  # 10 AM every day
        "is_active": True,
        "org_id": str(test_user.org_id),  # Include the organization ID
    }
    
    response = client.post(
        f"/workflows/",
        json=workflow_data,
        headers=auth_headers,
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == workflow_data["name"]
    assert data["description"] == workflow_data["description"]
    assert data["schedule"] == workflow_data["schedule"]
    assert data["is_active"] == workflow_data["is_active"]
    assert "id" in data
    assert "user_id" in data
    assert "org_id" in data


def test_get_workflows(client, auth_headers, test_workflow):
    """Test getting all workflows for a user."""
    response = client.get(
        f"/workflows/",
        headers=auth_headers,
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1  # Should have at least the test workflow
    
    # Check if the test workflow is in the list
    workflow_ids = [workflow["id"] for workflow in data]
    assert str(test_workflow.id) in workflow_ids


def test_get_workflow(client, auth_headers, test_workflow):
    """Test getting a specific workflow."""
    response = client.get(
        f"/workflows/{test_workflow.id}",
        headers=auth_headers,
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(test_workflow.id)
    assert data["name"] == test_workflow.name
    assert data["description"] == test_workflow.description
    assert data["schedule"] == test_workflow.schedule
    assert data["is_active"] == test_workflow.is_active


def test_update_workflow(client, auth_headers, test_workflow):
    """Test updating a workflow."""
    update_data = {
        "name": "Updated Workflow Name",
        "description": "Updated workflow description",
        "schedule": "0 12 * * *",  # 12 PM every day
    }
    
    response = client.put(
        f"/workflows/{test_workflow.id}",
        json=update_data,
        headers=auth_headers,
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(test_workflow.id)
    assert data["name"] == update_data["name"]
    assert data["description"] == update_data["description"]
    assert data["schedule"] == update_data["schedule"]


def test_delete_workflow(client, auth_headers, test_workflow):
    """Test deleting a workflow."""
    response = client.delete(
        f"/workflows/{test_workflow.id}",
        headers=auth_headers,
    )
    
    assert response.status_code == 204
    
    # Check that the workflow is gone
    response = client.get(
        f"/workflows/{test_workflow.id}",
        headers=auth_headers,
    )
    assert response.status_code == 404


def test_trigger_workflow(client, auth_headers, test_workflow):
    """Test triggering a workflow."""
    response = client.post(
        f"/workflows/{test_workflow.id}/trigger",
        headers=auth_headers,
    )
    
    assert response.status_code == 202
    data = response.json()
    assert data["status"] == "triggered"
    assert data["workflow_id"] == str(test_workflow.id)
    assert "message" in data