"""
Test file to validate our test structure using the mock app.
"""
import pytest
import json
from tests.mock_app import (
    User, Organization, Workflow, Task, WorkflowLog,
    MockSession, WorkflowEngine, WorkflowValidationError, 
    GitHubClient, SlackClient, GoogleSheetsClient
)

# Fixtures
@pytest.fixture
def mock_db():
    return MockSession()

@pytest.fixture
def test_org():
    return Organization(name="Test Organization")

@pytest.fixture
def test_user(test_org):
    return User(email="test@example.com", name="Test User", org_id=test_org.id)

@pytest.fixture
def test_workflow(test_user):
    return Workflow(
        name="Test Workflow",
        description="A test workflow",
        user_id=test_user.id,
        org_id=test_user.org_id
    )

@pytest.fixture
def test_task(test_workflow):
    return Task(
        name="Test Task",
        description="A test task",
        workflow_id=test_workflow.id,
        type="webhook",
        config={"url": "https://example.com", "method": "POST"},
        order_index=1
    )

@pytest.fixture
def workflow_engine():
    return WorkflowEngine()

@pytest.fixture
def github_client():
    return GitHubClient(access_token="test_token")

@pytest.fixture
def slack_client():
    return SlackClient(api_token="xoxb-test-token", channel="#test")

@pytest.fixture
def google_sheets_client():
    return GoogleSheetsClient(credentials={"token": "test_token"}, spreadsheet_id="test_id")

# Tests for models
def test_user_creation():
    """Test creating a user."""
    user = User(email="test@example.com", name="Test User")
    assert user.email == "test@example.com"
    assert user.name == "Test User"
    assert user.is_active is True

def test_organization_creation():
    """Test creating an organization."""
    org = Organization(name="Test Organization")
    assert org.name == "Test Organization"
    assert org.slug == "test-organization"
    assert org.is_active is True

def test_workflow_creation():
    """Test creating a workflow."""
    workflow = Workflow(name="Test Workflow", description="Test description")
    assert workflow.name == "Test Workflow"
    assert workflow.description == "Test description"
    assert workflow.is_active is True
    assert len(workflow.tasks) == 0

def test_task_creation():
    """Test creating a task."""
    task = Task(name="Test Task", type="webhook", config={"url": "https://example.com"})
    assert task.name == "Test Task"
    assert task.type == "webhook"
    assert task.config["url"] == "https://example.com"
    assert task.is_active is True

# Tests for workflow engine
def test_workflow_validation(workflow_engine, test_workflow, test_task):
    """Test workflow validation."""
    # Add task to workflow
    test_workflow.tasks.append(test_task)
    
    # Validation should pass
    assert workflow_engine.validate_workflow(test_workflow) is True

def test_workflow_validation_inactive(workflow_engine, test_workflow):
    """Test validation with inactive workflow."""
    test_workflow.is_active = False
    
    # Should raise validation error
    with pytest.raises(WorkflowValidationError, match="Workflow is not active"):
        workflow_engine.validate_workflow(test_workflow)

def test_workflow_execution(workflow_engine, test_workflow, test_task, mock_db):
    """Test workflow execution."""
    # Add task to workflow
    test_workflow.tasks.append(test_task)
    
    # Execute workflow
    result = workflow_engine.execute_workflow(test_workflow, mock_db)
    
    # Check result
    assert result["status"] == "success"
    assert len(result["tasks"]) == 1
    assert result["tasks"][0]["status"] == "success"
    
    # Check that log was added to db
    assert len(mock_db.added) == 1
    assert isinstance(mock_db.added[0], WorkflowLog)
    assert mock_db.added[0].workflow_id == test_workflow.id

# Tests for integration clients
def test_github_client(github_client):
    """Test GitHub client."""
    repo_info = github_client.get_repository_info()
    assert repo_info["name"] == "test_repo"
    assert repo_info["full_name"] == "test_owner/test_repo"

def test_slack_client(slack_client):
    """Test Slack client."""
    result = slack_client.post_message("Hello, world!")
    assert result["ok"] is True
    assert "ts" in result

def test_google_sheets_client(google_sheets_client):
    """Test Google Sheets client."""
    spreadsheet_info = google_sheets_client.get_spreadsheet_info()
    assert spreadsheet_info["spreadsheetId"] == "1ABC123def456_789XYZ"
    assert spreadsheet_info["properties"]["title"] == "Test Spreadsheet"