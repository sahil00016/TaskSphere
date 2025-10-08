import pytest
from unittest.mock import patch, MagicMock
import json
import uuid

from app.services.workflow_engine import (
    WorkflowEngine,
    WorkflowExecutionContext,
    WorkflowValidationError
)
from app.db.models.workflow import Workflow
from app.db.models.task import Task
from app.db.models.log import WorkflowLog


@pytest.fixture
def workflow_engine():
    """
    Create a workflow engine for testing.
    """
    return WorkflowEngine()


@pytest.fixture
def sample_workflow():
    """
    Create a sample workflow with tasks.
    """
    workflow_id = uuid.uuid4()
    
    workflow = MagicMock(spec=Workflow)
    workflow.id = workflow_id
    workflow.name = "Test Workflow"
    workflow.is_active = True
    
    tasks = [
        MagicMock(spec=Task, id=uuid.uuid4(), name="Task 1", type="webhook", 
                 position=1, workflow_id=workflow_id, 
                 config=json.dumps({"url": "https://example.com/webhook1", "method": "GET"}),
                 is_active=True),
        MagicMock(spec=Task, id=uuid.uuid4(), name="Task 2", type="api_call", 
                 position=2, workflow_id=workflow_id, 
                 config=json.dumps({"url": "https://api.example.com", "method": "POST", "body": {"key": "value"}}),
                 is_active=True),
        MagicMock(spec=Task, id=uuid.uuid4(), name="Task 3", type="slack_notification", 
                 position=3, workflow_id=workflow_id, 
                 config=json.dumps({"message": "Workflow completed", "channel": "#notifications"}),
                 is_active=True)
    ]
    
    workflow.tasks = tasks
    return workflow


def test_workflow_validation_valid(workflow_engine, sample_workflow):
    """
    Test validating a valid workflow.
    """
    # Call the validation method
    result = workflow_engine.validate_workflow(sample_workflow)
    
    # Should pass validation
    assert result is True


def test_workflow_validation_inactive(workflow_engine, sample_workflow):
    """
    Test validating an inactive workflow.
    """
    # Make workflow inactive
    sample_workflow.is_active = False
    
    # Should raise validation error
    with pytest.raises(WorkflowValidationError, match="Workflow is not active"):
        workflow_engine.validate_workflow(sample_workflow)


def test_workflow_validation_no_tasks(workflow_engine, sample_workflow):
    """
    Test validating a workflow with no tasks.
    """
    # Remove all tasks
    sample_workflow.tasks = []
    
    # Should raise validation error
    with pytest.raises(WorkflowValidationError, match="Workflow has no tasks"):
        workflow_engine.validate_workflow(sample_workflow)


def test_workflow_validation_inactive_task(workflow_engine, sample_workflow):
    """
    Test validating a workflow with an inactive task.
    """
    # Make one task inactive
    sample_workflow.tasks[1].is_active = False
    
    # Should raise validation error
    with pytest.raises(WorkflowValidationError, match="contains inactive tasks"):
        workflow_engine.validate_workflow(sample_workflow)


def test_workflow_validation_invalid_task_config(workflow_engine, sample_workflow):
    """
    Test validating a workflow with invalid task configuration.
    """
    # Set invalid JSON config
    sample_workflow.tasks[0].config = "invalid-json"
    
    # Should raise validation error
    with pytest.raises(WorkflowValidationError, match="Invalid task configuration"):
        workflow_engine.validate_workflow(sample_workflow)


@patch("app.services.workflow_engine.WorkflowEngine._execute_task")
def test_execute_workflow(mock_execute_task, workflow_engine, sample_workflow, db):
    """
    Test executing a workflow.
    """
    # Mock the task execution to return success
    mock_execute_task.side_effect = [
        {"status": "success", "result": {"message": "Task 1 executed"}},
        {"status": "success", "result": {"message": "Task 2 executed"}},
        {"status": "success", "result": {"message": "Task 3 executed"}},
    ]
    
    # Mock the database session
    mock_db = MagicMock()
    
    # Call the execute workflow method
    result = workflow_engine.execute_workflow(sample_workflow, mock_db)
    
    # Verify the result
    assert result["status"] == "success"
    assert len(result["tasks"]) == 3
    assert all(task["status"] == "success" for task in result["tasks"])
    
    # Verify that all tasks were executed
    assert mock_execute_task.call_count == 3
    
    # Verify that logs were created
    mock_db.add.assert_called()  # At least one log entry should have been added


@patch("app.services.workflow_engine.WorkflowEngine._execute_task")
def test_execute_workflow_with_task_failure(mock_execute_task, workflow_engine, sample_workflow):
    """
    Test executing a workflow with a task failure.
    """
    # Mock the task execution to return failure for the second task
    mock_execute_task.side_effect = [
        {"status": "success", "result": {"message": "Task 1 executed"}},
        {"status": "error", "error": "API call failed", "details": {"code": 500}},
        # Third task should not execute due to failure
    ]
    
    # Mock the database session
    mock_db = MagicMock()
    
    # Call the execute workflow method
    result = workflow_engine.execute_workflow(sample_workflow, mock_db)
    
    # Verify the result
    assert result["status"] == "error"
    assert len(result["tasks"]) == 2  # Only 2 tasks should have results
    assert result["tasks"][0]["status"] == "success"
    assert result["tasks"][1]["status"] == "error"
    assert "error" in result["tasks"][1]
    
    # Verify that only 2 tasks were executed
    assert mock_execute_task.call_count == 2


def test_workflow_execution_context():
    """
    Test the workflow execution context.
    """
    # Create a context
    context = WorkflowExecutionContext()
    
    # Add data to the context
    context.add_result("task1", {"status": "success", "data": {"id": 123}})
    context.add_result("task2", {"status": "success", "count": 5})
    
    # Get data from the context
    assert context.get_result("task1")["data"]["id"] == 123
    assert context.get_result("task2")["count"] == 5
    
    # Test the task_results property
    all_results = context.task_results
    assert "task1" in all_results
    assert "task2" in all_results
    
    # Test getting a non-existent result
    assert context.get_result("non_existent") is None


@patch("app.services.task_executor.execute_webhook_task")
def test_execute_webhook_task(mock_execute_webhook, workflow_engine):
    """
    Test executing a webhook task.
    """
    # Create a task
    task = MagicMock(spec=Task)
    task.id = uuid.uuid4()
    task.type = "webhook"
    task.config = json.dumps({"url": "https://example.com/webhook", "method": "POST"})
    
    # Mock the webhook execution
    mock_execute_webhook.return_value = {"status": "success", "result": {"status_code": 200}}
    
    # Create a context
    context = WorkflowExecutionContext()
    
    # Execute the task
    result = workflow_engine._execute_task(task, context)
    
    # Verify the result
    assert result["status"] == "success"
    assert "result" in result
    assert mock_execute_webhook.called


@patch("app.services.workflow_engine.WorkflowEngine.validate_workflow")
@patch("app.services.workflow_engine.WorkflowEngine.execute_workflow")
def test_trigger_workflow(mock_execute, mock_validate, workflow_engine, sample_workflow):
    """
    Test triggering a workflow.
    """
    # Mock validation and execution
    mock_validate.return_value = True
    mock_execute.return_value = {"status": "success", "tasks": []}
    
    # Mock database session
    mock_db = MagicMock()
    
    # Call the trigger method
    result = workflow_engine.trigger_workflow(sample_workflow, mock_db)
    
    # Verify the result
    assert result["status"] == "success"
    assert mock_validate.called
    assert mock_execute.called