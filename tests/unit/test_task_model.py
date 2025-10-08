import pytest
from uuid import uuid4
import json

from app.db.models.task import Task


def test_task_creation(db, test_workflow):
    """
    Test creating a new task.
    """
    # Create a task
    task = Task(
        name="New Test Task",
        description="A new test task",
        workflow_id=test_workflow.id,
        type="webhook",
        config={"url": "https://example.com/webhook", "method": "POST"},
        order_index=1,
        is_active=True
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    
    # Check that the task was created
    assert task.id is not None
    assert task.name == "New Test Task"
    assert task.description == "A new test task"
    assert task.workflow_id == test_workflow.id
    assert task.type == "webhook"
    assert task.config["url"] == "https://example.com/webhook"
    assert task.order_index == 1
    assert task.is_active is True


def test_task_relationships(db, test_task, test_workflow):
    """
    Test task relationships.
    """
    # Get the task from the database
    task = db.query(Task).filter(Task.id == test_task.id).first()
    
    # Check workflow relationship
    assert task.workflow is not None
    assert task.workflow.id == test_workflow.id
    

def test_task_config_json(db, test_task):
    """
    Test task config as JSON.
    """
    # Get the task from the database
    task = db.query(Task).filter(Task.id == test_task.id).first()
    
    # Check that config is a dict
    assert isinstance(task.config, dict)
    
    # Update with new config
    new_config = {"url": "https://example.com/updated", "method": "PUT", "headers": {"Authorization": "Bearer token"}}
    task.config = new_config
    db.commit()
    db.refresh(task)
    
    # Check updated config
    assert task.config["url"] == "https://example.com/updated"
    assert task.config["method"] == "PUT"
    assert task.config["headers"]["Authorization"] == "Bearer token"


def test_task_update(db, test_task):
    """
    Test updating a task.
    """
    # Get the task from the database
    task = db.query(Task).filter(Task.id == test_task.id).first()
    
    # Update the task
    task.name = "Updated Task"
    task.description = "Updated description"
    task.type = "api_call"
    task.is_active = False
    db.commit()
    db.refresh(task)
    
    # Check that the task was updated
    assert task.name == "Updated Task"
    assert task.description == "Updated description"
    assert task.type == "api_call"
    assert task.is_active is False


def test_task_deletion(db, test_task):
    """
    Test deleting a task.
    """
    # Get the task ID
    task_id = test_task.id
    
    # Delete the task
    db.delete(test_task)
    db.commit()
    
    # Check that the task was deleted
    task = db.query(Task).filter(Task.id == task_id).first()
    assert task is None


def test_task_ordering(db, test_workflow):
    """
    Test task order_index ordering.
    """
    # Create multiple tasks with different order_index
    tasks = []
    for i in range(1, 6):
        task = Task(
            name=f"Task {i}",
            description=f"Test task {i}",
            workflow_id=test_workflow.id,
            type="webhook",
            config={"url": f"https://example.com/webhook/{i}", "method": "POST"},
            order_index=i,
            is_active=True
        )
        db.add(task)
        tasks.append(task)
    db.commit()
    
    # Refresh tasks from database with ordered order_index
    workflow_tasks = db.query(Task).filter(Task.workflow_id == test_workflow.id).order_by(Task.order_index).all()
    
    # Check ordering
    for i, task in enumerate(workflow_tasks):
        if i < len(workflow_tasks) - 1:
            assert task.order_index < workflow_tasks[i+1].order_index
    
    # Test reordering
    tasks[0].order_index = 10  # Move first task to the end
    db.commit()
    
    # Check new ordering
    workflow_tasks = db.query(Task).filter(Task.workflow_id == test_workflow.id).order_by(Task.order_index).all()
    assert workflow_tasks[-1].name == "Task 1"  # First task should now be last