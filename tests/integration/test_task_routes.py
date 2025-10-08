import pytest
from fastapi import status
from uuid import uuid4
import json


def test_create_task(client, auth_headers, test_workflow):
    """
    Test creating a new task within a workflow.
    """
    # Create task data
    task_data = {
        "name": "API Test Task",
        "description": "A task created through the API",
        "type": "webhook",
        "config": {"url": "https://example.com/webhook", "method": "POST"},
        "position": 1,
        "is_active": True
    }
    
    # Send request to create task
    response = client.post(
        f"/api/workflows/{test_workflow.id}/tasks/", 
        json=task_data, 
        headers=auth_headers
    )
    
    # Check response
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == task_data["name"]
    assert data["description"] == task_data["description"]
    assert data["type"] == task_data["type"]
    assert data["position"] == task_data["position"]
    assert data["is_active"] == task_data["is_active"]
    assert "id" in data
    assert "workflow_id" in data
    assert data["workflow_id"] == str(test_workflow.id)
    

def test_get_tasks(client, auth_headers, test_workflow, test_task):
    """
    Test getting all tasks for a workflow.
    """
    # Send request to get tasks
    response = client.get(
        f"/api/workflows/{test_workflow.id}/tasks/", 
        headers=auth_headers
    )
    
    # Check response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    
    # Check that the test task is in the list
    task_ids = [t["id"] for t in data]
    assert str(test_task.id) in task_ids


def test_get_task_by_id(client, auth_headers, test_workflow, test_task):
    """
    Test getting a specific task by ID.
    """
    # Send request to get the task
    response = client.get(
        f"/api/workflows/{test_workflow.id}/tasks/{test_task.id}", 
        headers=auth_headers
    )
    
    # Check response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == str(test_task.id)
    assert data["name"] == test_task.name
    assert data["workflow_id"] == str(test_workflow.id)


def test_update_task(client, auth_headers, test_workflow, test_task):
    """
    Test updating a task.
    """
    # Update data
    update_data = {
        "name": "Updated Task Name",
        "description": "Updated task description",
        "type": "api_call",
        "config": {"url": "https://api.example.com/v2", "method": "GET"},
        "is_active": False
    }
    
    # Send request to update the task
    response = client.put(
        f"/api/workflows/{test_workflow.id}/tasks/{test_task.id}", 
        json=update_data,
        headers=auth_headers
    )
    
    # Check response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == update_data["name"]
    assert data["description"] == update_data["description"]
    assert data["type"] == update_data["type"]
    assert data["is_active"] == update_data["is_active"]


def test_delete_task(client, auth_headers, test_workflow, test_task):
    """
    Test deleting a task.
    """
    # Send request to delete the task
    response = client.delete(
        f"/api/workflows/{test_workflow.id}/tasks/{test_task.id}", 
        headers=auth_headers
    )
    
    # Check response
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    # Verify the task is deleted by trying to fetch it
    response = client.get(
        f"/api/workflows/{test_workflow.id}/tasks/{test_task.id}", 
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_reorder_tasks(client, auth_headers, test_workflow, create_multiple_tasks):
    """
    Test reordering tasks within a workflow.
    """
    # Create multiple tasks
    tasks = create_multiple_tasks(test_workflow.id, 5)
    task_ids = [str(task.id) for task in tasks]
    
    # New order - reverse the current order
    new_order = list(reversed(task_ids))
    
    # Send request to reorder tasks
    response = client.post(
        f"/api/workflows/{test_workflow.id}/tasks/reorder",
        json={"task_ids": new_order},
        headers=auth_headers
    )
    
    # Check response
    assert response.status_code == status.HTTP_200_OK
    
    # Verify the new order
    response = client.get(
        f"/api/workflows/{test_workflow.id}/tasks/",
        headers=auth_headers
    )
    data = response.json()
    
    # Extract task IDs in the order they appear
    returned_task_ids = [task["id"] for task in data]
    
    # Check that the first few task IDs match our reordered list
    # (there might be other tasks in the workflow)
    for i in range(min(len(new_order), len(returned_task_ids))):
        assert new_order[i] == returned_task_ids[i]


def test_unauthorized_task_access(client, auth_headers, other_user_workflow):
    """
    Test that a user cannot access tasks from another organization's workflow.
    """
    # Try to access tasks from another org's workflow
    response = client.get(
        f"/api/workflows/{other_user_workflow.id}/tasks/", 
        headers=auth_headers
    )
    
    # Check response - should be forbidden or not found
    assert response.status_code in [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND]


def test_execute_task(client, auth_headers, test_workflow, test_task, mocker):
    """
    Test executing a task manually.
    """
    # Mock the task execution service
    mock_execute = mocker.patch("app.services.task_execution.execute_task")
    mock_execute.return_value = {"status": "success", "result": {"message": "Task executed successfully"}}
    
    # Send request to execute the task
    response = client.post(
        f"/api/workflows/{test_workflow.id}/tasks/{test_task.id}/execute",
        headers=auth_headers
    )
    
    # Check response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "success"
    assert "result" in data
    
    # Verify the mock was called
    mock_execute.assert_called_once_with(test_task.id)