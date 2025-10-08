import pytest
from unittest.mock import patch, MagicMock, ANY
import uuid
from datetime import datetime, timezone

from app.db.models.task import Task, TaskStatus, RetryStrategy
from app.services.workflow_engine import WorkflowEngine


@pytest.fixture
def task():
    """Create a mock task fixture."""
    task = MagicMock(spec=Task)
    task.id = uuid.uuid4()
    task.status = TaskStatus.PENDING
    task.retry_strategy = RetryStrategy.EXPONENTIAL
    task.retries = 0
    task.max_retries = 3
    task.retry_delay = 60
    task.retry_max_delay = 3600
    task.retry_jitter = False
    return task


@pytest.mark.asyncio
async def test_failed_task_with_retry(task):
    """Test that a failed task is scheduled for retry if retries are enabled."""
    # Set up the retry calculator mocks
    with patch('app.services.workflow_engine.RetryCalculator') as mock_retry:
        mock_retry.should_retry.return_value = True
        mock_retry.calculate_next_retry_time.return_value = datetime(2023, 8, 5, 12, 0, 0, tzinfo=timezone.utc)
        mock_retry.calculate_retry_delay.return_value = 60
        
        # Create a failing function that raises an exception
        async def failing_task(*args, **kwargs):
            raise ValueError("Test exception")
        
        # Mock the execution of a task with the failing function
        with patch.object(WorkflowEngine, '_execute_api_call_task', side_effect=failing_task):
            # Mock the celery app
            with patch('app.services.workflow_engine.celery_app') as mock_celery:
                # Mock the log_task_event function
                with patch('app.services.workflow_engine.log_task_event') as mock_log:
                    # Execute the task (which will fail)
                    task.type = "api_call"
                    result = await WorkflowEngine.execute_task(task, {}, {})
                    
                    # Check that retry was scheduled
                    mock_retry.should_retry.assert_called_once_with(task, ANY)
                    mock_retry.calculate_next_retry_time.assert_called_once_with(task)
                    mock_retry.calculate_retry_delay.assert_called_once_with(task)
                    
                    # Check that task was updated correctly
                    assert task.retries == 1
                    assert task.status == TaskStatus.RETRY
                    assert task.last_attempt_time is not None
                    assert task.next_retry_time is not None
                    
                    # Check that Celery task was scheduled
                    mock_celery.send_task.assert_called_once_with(
                        "worker.tasks.retry_task",
                        args=[str(task.id)],
                        countdown=60,
                        queue="retry"
                    )
                    
                    # Check the result contains retry info
                    assert result["success"] is False
                    assert result["retry"] is True
                    assert result["retry_count"] == 1
                    assert result["next_retry"] is not None


@pytest.mark.asyncio
async def test_failed_task_no_retry(task):
    """Test that a failed task is not retried if max retries are reached."""
    # Set up the retry calculator mock to return False
    with patch('app.services.workflow_engine.RetryCalculator') as mock_retry:
        mock_retry.should_retry.return_value = False
        
        # Create a failing function that raises an exception
        async def failing_task(*args, **kwargs):
            raise ValueError("Test exception")
        
        # Mock the execution of a task with the failing function
        with patch.object(WorkflowEngine, '_execute_api_call_task', side_effect=failing_task):
            # Mock the celery app
            with patch('app.services.workflow_engine.celery_app') as mock_celery:
                # Mock the log_task_event function
                with patch('app.services.workflow_engine.log_task_event') as mock_log:
                    # Execute the task (which will fail)
                    task.type = "api_call"
                    result = await WorkflowEngine.execute_task(task, {}, {})
                    
                    # Check that retry was not scheduled
                    mock_retry.should_retry.assert_called_once_with(task, ANY)
                    mock_celery.send_task.assert_not_called()
                    
                    # Check that task was marked as failed
                    assert task.status == TaskStatus.FAILED
                    
                    # Check the result does not have retry info
                    assert result["success"] is False
                    assert result["retry"] is False


@pytest.mark.asyncio
async def test_retry_task():
    """Test the retry_task method."""
    # Set up the mock DB and task
    mock_db = MagicMock()
    task_id = uuid.uuid4()
    mock_task = MagicMock(spec=Task)
    mock_task.status = TaskStatus.RETRY
    mock_task.retries = 1
    mock_task.max_retries = 3
    mock_task.id = task_id
    mock_task.workflow = MagicMock()
    
    with patch('app.db.crud.task.get_task_by_id', return_value=mock_task) as mock_get_task:
        # Mock the execute_task method
        with patch.object(WorkflowEngine, 'execute_task', return_value={"success": True}):
            # Call retry_task
            result = await WorkflowEngine.retry_task(task_id, mock_db)
            
            # Check that execute_task was called
            WorkflowEngine.execute_task.assert_called_once_with(mock_task, {}, {})
            
            # Check the result
            assert result == {"success": True}


@pytest.mark.asyncio
async def test_retry_task_not_found():
    """Test the retry_task method with a non-existent task."""
    # Set up the mock to return None (task not found)
    mock_db = MagicMock()
    task_id = uuid.uuid4()
    
    with patch('app.db.crud.task.get_task_by_id', return_value=None) as mock_get_task:
        with patch('app.services.workflow_engine.log_task_event') as mock_log:
            # Call retry_task
            result = await WorkflowEngine.retry_task(task_id, mock_db)
            
            # Check the result
            assert result["success"] is False
            assert result["error"] == "Task not found"


@pytest.mark.asyncio
async def test_retry_task_wrong_status():
    """Test the retry_task method with a task in the wrong status."""
    # Set up the mock task with a non-retryable status
    mock_db = MagicMock()
    task_id = uuid.uuid4()
    mock_task = MagicMock(spec=Task)
    mock_task.status = TaskStatus.RUNNING
    mock_task.id = task_id
    
    with patch('app.db.crud.task.get_task_by_id', return_value=mock_task) as mock_get_task:
        with patch('app.services.workflow_engine.log_task_event') as mock_log:
            # Call retry_task
            result = await WorkflowEngine.retry_task(task_id, mock_db)
            
            # Check the result
            assert result["success"] is False
            assert "Task not in retry state" in result["error"]