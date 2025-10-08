import pytest
from fastapi import status
from uuid import uuid4


def test_create_workflow(client, auth_headers):
    """
    Test creating a new workflow.
    """
    # Create workflow data
    workflow_data = {
        "name": "New Workflow",
        "description": "A new workflow for testing",
        "is_active": True
    }
    
    # Send request to create workflow
    response = client.post("/api/workflows/", json=workflow_data, headers=auth_headers)
    
    # Check response
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == workflow_data["name"]
    assert data["description"] == workflow_data["description"]
    assert data["is_active"] == workflow_data["is_active"]
    assert "id" in data


def test_get_workflows(client, auth_headers, test_workflow):
    """
    Test getting all workflows for the authenticated user.
    """
    # Send request to get workflows
    response = client.get("/api/workflows/", headers=auth_headers)
    
    # Check response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    
    # Check that the test workflow is in the list
    workflow_ids = [w["id"] for w in data]
    assert str(test_workflow.id) in workflow_ids


def test_get_workflow_by_id(client, auth_headers, test_workflow):
    """
    Test getting a specific workflow by ID.
    """
    # Send request to get the workflow
    response = client.get(f"/api/workflows/{test_workflow.id}", headers=auth_headers)
    
    # Check response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == str(test_workflow.id)
    assert data["name"] == test_workflow.name
    assert data["description"] == test_workflow.description


def test_update_workflow(client, auth_headers, test_workflow):
    """
    Test updating a workflow.
    """
    # Update data
    update_data = {
        "name": "Updated Workflow Name",
        "description": "Updated workflow description",
        "is_active": False
    }
    
    # Send request to update the workflow
    response = client.put(
        f"/api/workflows/{test_workflow.id}", 
        json=update_data,
        headers=auth_headers
    )
    
    # Check response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == update_data["name"]
    assert data["description"] == update_data["description"]
    assert data["is_active"] == update_data["is_active"]


def test_delete_workflow(client, auth_headers, test_workflow):
    """
    Test deleting a workflow.
    """
    # Send request to delete the workflow
    response = client.delete(f"/api/workflows/{test_workflow.id}", headers=auth_headers)
    
    # Check response
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    # Verify the workflow is deleted by trying to fetch it
    response = client.get(f"/api/workflows/{test_workflow.id}", headers=auth_headers)
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_unauthorized_workflow_access(client, auth_headers, other_user_workflow):
    """
    Test that a user cannot access workflows from another organization.
    """
    # Try to access a workflow from another org
    response = client.get(f"/api/workflows/{other_user_workflow.id}", headers=auth_headers)
    
    # Check response - should be forbidden or not found
    assert response.status_code in [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND]


def test_workflow_pagination(client, auth_headers, create_multiple_workflows):
    """
    Test pagination of workflows list.
    """
    # Create 25 workflows
    workflows = create_multiple_workflows(25)
    
    # Get first page (default page size is 10)
    response = client.get("/api/workflows/?page=1&size=10", headers=auth_headers)
    
    # Check response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert "size" in data
    assert len(data["items"]) == 10
    assert data["page"] == 1
    assert data["size"] == 10
    assert data["total"] >= 25  # There could be other workflows too
    
    # Get second page
    response = client.get("/api/workflows/?page=2&size=10", headers=auth_headers)
    
    # Check response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data["items"]) == 10
    assert data["page"] == 2


def test_workflow_filtering(client, auth_headers, create_multiple_workflows):
    """
    Test filtering workflows by name and status.
    """
    # Create workflows with specific names and statuses
    workflows = create_multiple_workflows(5, name_prefix="FilterTest", is_active=True)
    workflows += create_multiple_workflows(5, name_prefix="OtherTest", is_active=False)
    
    # Filter by name
    response = client.get("/api/workflows/?name=FilterTest", headers=auth_headers)
    
    # Check response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    if isinstance(data, dict) and "items" in data:  # Paginated response
        items = data["items"]
    else:  # List response
        items = data
    assert len(items) >= 5
    for item in items:
        assert "FilterTest" in item["name"]
    
    # Filter by status
    response = client.get("/api/workflows/?is_active=false", headers=auth_headers)
    
    # Check response
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    if isinstance(data, dict) and "items" in data:  # Paginated response
        items = data["items"]
    else:  # List response
        items = data
    assert len(items) >= 5
    for item in items:
        assert item["is_active"] is False