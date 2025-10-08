import os
import pytest
from typing import Dict, Generator, Any
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy_utils import database_exists, create_database, drop_database

from app.main import app
from app.db.session import Base, get_db
from app.core.config import settings
from app.core.security import create_access_token
from app.db.models.user import User
from app.db.models.organization import Organization
from app.db.models.workflow import Workflow
from app.db.models.task import Task
from app.db.models.log import WorkflowLog

# Set environment variables for testing
os.environ["USE_SQLITE_FOR_TESTS"] = "true"
os.environ["USE_SUPABASE"] = "false"

# Use SQLite in-memory database for testing
# This avoids direct PostgreSQL connections to Supabase which aren't allowed
TEST_DATABASE_URL = "sqlite:///:memory:"

# Create test engine with SQLite-specific settings
engine = create_engine(
    TEST_DATABASE_URL,
    # SQLite-specific connect args
    connect_args={"check_same_thread": False}
)

# Test session factory
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session")
def db_engine():
    """
    Create a test database and return the engine.
    """
    # Create tables in the SQLite in-memory database
    Base.metadata.create_all(bind=engine)
    
    # Return the engine for use in tests
    yield engine
    
    # For in-memory SQLite, no need to drop tables as they're automatically deleted
    # when the connection is closed


@pytest.fixture(scope="function")
def db(db_engine) -> Generator[Session, None, None]:
    """
    Create a new database session for each test.
    """
    connection = db_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db) -> Generator[TestClient, None, None]:
    """
    Create a test client with a test database session.
    """
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def test_org(db) -> Organization:
    """
    Create a test organization.
    """
    org = Organization(name="Test Organization")
    db.add(org)
    db.commit()
    db.refresh(org)
    return org


@pytest.fixture(scope="function")
def test_user(db, test_org) -> User:
    """
    Create a test user.
    """
    from app.core.security import get_password_hash
    
    user = User(
        email="test@example.com",
        name="Test User",
        password_hash=get_password_hash("password"),
        org_id=test_org.id
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture(scope="function")
def token_headers(test_user) -> Dict[str, str]:
    """
    Create token headers for a test user.
    """
    access_token = create_access_token(subject=test_user.id)
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture(scope="function")
def test_workflow(db, test_user) -> Workflow:
    """
    Create a test workflow.
    """
    workflow = Workflow(
        name="Test Workflow",
        description="A test workflow",
        user_id=test_user.id,
        org_id=test_user.org_id,
        is_active=True
    )
    db.add(workflow)
    db.commit()
    db.refresh(workflow)
    return workflow


@pytest.fixture(scope="function")
def test_task(db, test_workflow) -> Task:
    """
    Create a test task.
    """
    from app.db.models.task import TaskType
    import json
    
    task = Task(
        name="Test Task",
        description="A task for testing",
        workflow_id=test_workflow.id,
        type=TaskType.API_CALL,
        config={
            "url": "https://httpbin.org/get",
            "method": "GET",
            "headers": {"Content-Type": "application/json"}
        },
        order_index=0,
        is_active=True
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@pytest.fixture(scope="function")
def other_test_user(db) -> User:
    """
    Create another test user in a different organization for testing multi-tenancy.
    """
    from app.core.security import get_password_hash
    
    # Create another organization
    other_org = Organization(name="Other Organization")
    db.add(other_org)
    db.commit()
    
    # Create a user in that organization
    other_user = User(
        email="other@example.com",
        name="Other User",
        password_hash=get_password_hash("password"),
        org_id=other_org.id
    )
    db.add(other_user)
    db.commit()
    db.refresh(other_user)
    return other_user


@pytest.fixture(scope="function")
def other_token_headers(other_test_user) -> Dict[str, str]:
    """
    Create token headers for the other test user.
    """
    access_token = create_access_token(subject=other_test_user.id)
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture(scope="function")
def other_user_workflow(db, other_test_user) -> Workflow:
    """
    Create a workflow owned by the other test user.
    """
    workflow = Workflow(
        name="Other User's Workflow",
        description="A workflow owned by another user",
        user_id=other_test_user.id,
        org_id=other_test_user.org_id,
        is_active=True
    )
    db.add(workflow)
    db.commit()
    db.refresh(workflow)
    return workflow


@pytest.fixture(scope="function")
def create_multiple_workflows(db, test_user):
    """
    Create multiple workflows for pagination testing.
    """
    from datetime import datetime, timedelta
    
    def _create_workflows(count, name_prefix="TestWorkflow", is_active=True):
        workflows = []
        for i in range(count):
            workflow = Workflow(
                name=f"{name_prefix} {i+1}",
                description=f"Description for {name_prefix} {i+1}",
                user_id=test_user.id,
                org_id=test_user.org_id,
                is_active=is_active,
                created_at=datetime.utcnow() - timedelta(days=i)  # Different creation times
            )
            db.add(workflow)
            workflows.append(workflow)
        
        db.commit()
        for workflow in workflows:
            db.refresh(workflow)
        
        return workflows
    
    return _create_workflows


@pytest.fixture(scope="function")
def create_multiple_tasks(db):
    """
    Create multiple tasks for a workflow.
    """
    import json
    from app.db.models.task import TaskType
    
    def _create_tasks(workflow_id, count):
        tasks = []
        for i in range(count):
            task = Task(
                name=f"Task {i+1}",
                description=f"Description for Task {i+1}",
                workflow_id=workflow_id,
                type=TaskType.API_CALL,
                config={
                    "url": f"https://example.com/webhook/{i+1}",
                    "method": "POST"
                },
                order_index=i,
                is_active=True
            )
            db.add(task)
            tasks.append(task)
        
        db.commit()
        for task in tasks:
            db.refresh(task)
        
        return tasks
    
    return _create_tasks


@pytest.fixture
def mock_responses():
    """
    Import and yield the responses library for mocking HTTP requests.
    """
    try:
        import responses
        with responses.RequestsMock() as rsps:
            yield rsps
    except ImportError:
        pytest.skip("responses library not installed")
        yield None