import json
import uuid
import os
from typing import Dict, Any, Union

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from tests.api.test_adapter import test_adapter
from app.schemas.user import User
from app.schemas.workflow import Workflow
from app.schemas.task import Task
from app.main import app
from app.db.session import Base


import sqlite3

# Create a shared in-memory SQLite database connection
# This ensures all database connections share the same memory database
sqlite_connection = sqlite3.connect('file:memdb?mode=memory&cache=shared', 
                                     uri=True, 
                                     check_same_thread=False)

@pytest.fixture(scope="session")
def engine():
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
    
    # Create all tables in the engine
    Base.metadata.create_all(engine)
    
    yield engine
    
    # Close the connection after all tests
    sqlite_connection.close()

@pytest.fixture
def db(engine):
    """Return a database session for testing."""
    # Create a new sessionmaker
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # Create a new session
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()

@pytest.fixture
def client(db):
    """Return a test client for the API with dependency override."""
    # Override the get_db dependency to use our test db
    from app.db.session import get_db
    app.dependency_overrides[get_db] = lambda: db
    
    # Return the test client
    with TestClient(app) as test_client:
        yield test_client
    
    # Clear the override after test
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db: Session):
    """Create a test user in the database."""
    email = f"task-test-{uuid.uuid4()}@example.com"
    db_obj = test_adapter.create_test_user(
        db, 
        email=email, 
        password="password123", 
        name="Task Test User"
    )
    return db_obj


@pytest.fixture
def auth_headers(client, test_user) -> Dict[str, str]:
    """Get authentication headers for the test user."""
    # Log in and get token
    login_data = {
        "username": test_adapter.get_email(test_user),  # OAuth2 uses username field
        "password": "password123",
    }
    r = client.post(f"/auth/login", data=login_data)
    tokens = r.json()
    access_token = tokens["access_token"]
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def test_workflow(db: Session, test_user):
    """Create a test workflow in the database."""
    db_obj = test_adapter.create_test_workflow(
        db=db,
        name="Task Test Workflow",
        description="Test workflow for task tests", 
        is_active=True,
        user_id=test_adapter.get_id(test_user),
        org_id=test_adapter.get_org_id(test_user)
    )
    return db_obj


@pytest.fixture
def test_task(db: Session, test_workflow):
    """Create a test task in the database."""
    db_obj = test_adapter.create_test_task(
        db=db,
        name="Test Task",
        task_type="api_call",
        config={
            "url": "https://api.example.com/test",
            "method": "GET",
            "headers": {"Content-Type": "application/json"}
        },
        order_index=0,
        workflow_id=test_adapter.get_id(test_workflow)
    )
    return db_obj


def test_create_task(client, auth_headers, test_workflow):
    """Test creating a new task."""
    task_data = {
        "name": "API Task",
        "type": "api_call",
        "config": {
            "url": "https://api.example.com/endpoint",
            "method": "POST",
            "headers": {"Content-Type": "application/json"},
            "body": {"key": "value"}
        },
        "order_index": 0,
    }
    
    response = client.post(
        f"/tasks/{test_workflow.id}/",
        json=task_data,
        headers=auth_headers,
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == task_data["name"]
    assert data["type"] == task_data["type"]
    assert data["config"] == task_data["config"]
    assert data["order_index"] == task_data["order_index"]
    assert "id" in data
    assert data["workflow_id"] == str(test_workflow.id)


def test_get_tasks(client, auth_headers, test_workflow, test_task):
    """Test getting all tasks for a workflow."""
    response = client.get(
        f"/tasks/{test_workflow.id}/",
        headers=auth_headers,
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1  # Should have at least the test task
    
    # Check if the test task is in the list
    task_ids = [task["id"] for task in data]
    assert str(test_task.id) in task_ids


def test_get_task(client, auth_headers, test_workflow, test_task):
    """Test getting a specific task."""
    response = client.get(
        f"/tasks/{test_workflow.id}/{test_task.id}",
        headers=auth_headers,
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(test_task.id)
    assert data["name"] == test_task.name
    assert data["type"] == test_task.type
    assert data["config"] == test_task.config
    assert data["order_index"] == test_task.order_index


def test_update_task(client, auth_headers, test_workflow, test_task):
    """Test updating a task."""
    update_data = {
        "name": "Updated Task Name",
        "config": {
            "url": "https://api.example.com/updated",
            "method": "PUT",
            "headers": {"Content-Type": "application/json"}
        },
    }
    
    response = client.put(
        f"/tasks/{test_workflow.id}/{test_task.id}",
        json=update_data,
        headers=auth_headers,
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(test_task.id)
    assert data["name"] == update_data["name"]
    assert data["config"] == update_data["config"]
    assert data["workflow_id"] == str(test_workflow.id)


def test_delete_task(client, auth_headers, test_workflow, test_task):
    """Test deleting a task."""
    response = client.delete(
        f"/tasks/{test_workflow.id}/{test_task.id}",
        headers=auth_headers,
    )
    
    assert response.status_code == 204
    
    # Check that the task is gone
    response = client.get(
        f"/tasks/{test_workflow.id}/{test_task.id}",
        headers=auth_headers,
    )
    assert response.status_code == 404