import pytest
import uuid
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.db.models.task import Task, TaskStatus, RetryStrategy
from app.db.models.workflow import Workflow
from app.schemas.user import User


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def mock_get_current_user():
    with patch("app.api.dependencies.get_current_user") as mock:
        user = User(
            id=uuid.uuid4(),
            email="test@example.com",
            organization_id=uuid.uuid4(),
            is_active=True,
        )
        mock.return_value = user
        yield mock


@pytest.fixture
def mock_retry_endpoints(mock_get_current_user):
    """Mock all the necessary database calls for retry endpoints."""
    workflow_id = uuid.uuid4()
    task_id = uuid.uuid4()
    
    # Create a mock task
    task = MagicMock(spec=Task)
    task.id = task_id
    task.workflow_id = workflow_id
    task.status = TaskStatus.FAILED
    task.retries = 1
    task.max_retries = 3
    task.retry_strategy = RetryStrategy.EXPONENTIAL
    task.retry_delay = 60
    task.retry_max_delay = 3600
    task.retry_jitter = True
    task.last_attempt_time = None
    task.next_retry_time = None
    
    # Create a mock workflow
    workflow = MagicMock(spec=Workflow)
    workflow.id = workflow_id
    workflow.name = "Test Workflow"
    workflow.user_id = mock_get_current_user.return_value.id
    workflow.tasks = [task]
    task.workflow = workflow
    
    # Mock the get_by_user_and_id function
    with patch("app.db.crud.workflow.get_by_user_and_id") as mock_get_workflow:
        mock_get_workflow.return_value = workflow
        
        # Mock the get_by_workflow_and_id function
        with patch("app.db.crud.factory.CRUDFactory.get_task_crud") as mock_crud_factory:
            mock_task_crud = MagicMock()
            mock_task_crud.get_by_workflow_and_id.return_value = task
            mock_crud_factory.return_value = mock_task_crud
            
            # Mock the celery app
            with patch("app.core.celery_app.celery_app") as mock_celery:
                mock_celery.send_task.return_value = None
                
                # Mock the task log functions
                with patch("app.db.crud.task_log.get_logs_by_task_id") as mock_get_logs:
                    # Return some mock logs
                    mock_logs = [
                        MagicMock(
                            id=uuid.uuid4(),
                            task_id=task_id,
                            timestamp="2023-08-05T12:00:00",
                            status=TaskStatus.FAILED,
                            message="Task execution failed: Test error",
                            details={}
                        ),
                        MagicMock(
                            id=uuid.uuid4(),
                            task_id=task_id,
                            timestamp="2023-08-05T12:01:00",
                            status=TaskStatus.RETRY,
                            message="Task execution failed, will retry (1/3): Test error",
                            details={}
                        )
                    ]
                    mock_get_logs.return_value = mock_logs
                    
                    yield {
                        "workflow_id": workflow_id,
                        "task_id": task_id,
                        "task": task,
                        "workflow": workflow,
                        "celery": mock_celery
                    }


def test_retry_task_endpoint(client, mock_retry_endpoints):
    """Test the retry task endpoint."""
    workflow_id = mock_retry_endpoints["workflow_id"]
    task_id = mock_retry_endpoints["task_id"]
    
    # Make the request
    response = client.post(f"/task-retries/{workflow_id}/{task_id}/retry")
    
    # Check the response
    assert response.status_code == 200
    data = response.json()
    assert data["task_id"] == str(task_id)
    assert data["status"] == "retry_scheduled"
    
    # Check that celery task was scheduled
    mock_retry_endpoints["celery"].send_task.assert_called_once_with(
        "worker.tasks.retry_task",
        args=[str(task_id)],
        queue="retry"
    )
    
    # Check that task status was updated
    assert mock_retry_endpoints["task"].status == TaskStatus.RETRY


def test_retry_task_endpoint_not_found(client, mock_retry_endpoints):
    """Test the retry task endpoint with non-existent workflow."""
    # Make the mock workflow lookup return None
    with patch("app.db.crud.workflow.get_by_user_and_id", return_value=None):
        # Make the request
        response = client.post(f"/task-retries/{uuid.uuid4()}/{uuid.uuid4()}/retry")
        
        # Check the response
        assert response.status_code == 404
        data = response.json()
        assert "Workflow not found" in data["detail"]


def test_retry_task_endpoint_wrong_status(client, mock_retry_endpoints):
    """Test the retry task endpoint with a task in the wrong status."""
    workflow_id = mock_retry_endpoints["workflow_id"]
    task_id = mock_retry_endpoints["task_id"]
    
    # Change task status to running
    mock_retry_endpoints["task"].status = TaskStatus.RUNNING
    
    # Make the request
    response = client.post(f"/task-retries/{workflow_id}/{task_id}/retry")
    
    # Check the response
    assert response.status_code == 400
    data = response.json()
    assert "Task cannot be retried in current status" in data["detail"]


def test_get_retry_history_endpoint(client, mock_retry_endpoints):
    """Test the get retry history endpoint."""
    workflow_id = mock_retry_endpoints["workflow_id"]
    task_id = mock_retry_endpoints["task_id"]
    
    # Make the request
    response = client.get(f"/task-retries/{workflow_id}/{task_id}/retry-history")
    
    # Check the response
    assert response.status_code == 200
    data = response.json()
    assert data["task_id"] == str(task_id)
    assert data["workflow_id"] == str(workflow_id)
    assert data["current_status"] == mock_retry_endpoints["task"].status
    assert data["retries"] == mock_retry_endpoints["task"].retries
    assert data["max_retries"] == mock_retry_endpoints["task"].max_retries
    assert data["retry_strategy"] == mock_retry_endpoints["task"].retry_strategy
    assert len(data["retry_history"]) == 2  # We have 2 mock logs