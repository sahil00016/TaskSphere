import pytest
from uuid import uuid4

from app.db.models.workflow import Workflow


def test_workflow_creation(db, test_user):
    """
    Test creating a new workflow.
    """
    # Create a workflow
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
    
    # Check that the workflow was created
    assert workflow.id is not None
    assert workflow.name == "Test Workflow"
    assert workflow.description == "A test workflow"
    assert workflow.user_id == test_user.id
    assert workflow.org_id == test_user.org_id
    assert workflow.is_active is True


def test_workflow_relationships(db, test_workflow, test_user):
    """
    Test workflow relationships.
    """
    # Get the workflow from the database
    workflow = db.query(Workflow).filter(Workflow.id == test_workflow.id).first()
    
    # Check user relationship
    assert workflow.user is not None
    assert workflow.user.id == test_user.id
    
    # Check organization relationship
    assert workflow.organization is not None
    assert workflow.organization.id == test_user.org_id


def test_workflow_tasks_relationship(db, test_workflow, test_task):
    """
    Test workflow-tasks relationship.
    """
    # Get the workflow from the database
    workflow = db.query(Workflow).filter(Workflow.id == test_workflow.id).first()
    
    # Check tasks relationship
    assert workflow.tasks is not None
    assert len(workflow.tasks) == 1
    assert workflow.tasks[0].id == test_task.id
    assert workflow.tasks[0].name == "Test Task"


def test_workflow_update(db, test_workflow):
    """
    Test updating a workflow.
    """
    # Get the workflow from the database
    workflow = db.query(Workflow).filter(Workflow.id == test_workflow.id).first()
    
    # Update the workflow
    workflow.name = "Updated Workflow"
    workflow.description = "Updated description"
    workflow.is_active = False
    db.commit()
    db.refresh(workflow)
    
    # Check that the workflow was updated
    assert workflow.name == "Updated Workflow"
    assert workflow.description == "Updated description"
    assert workflow.is_active is False


def test_workflow_deletion(db, test_workflow):
    """
    Test deleting a workflow.
    """
    # Get the workflow from the database
    workflow = db.query(Workflow).filter(Workflow.id == test_workflow.id).first()
    
    # Delete the workflow
    db.delete(workflow)
    db.commit()
    
    # Check that the workflow was deleted
    workflow = db.query(Workflow).filter(Workflow.id == test_workflow.id).first()
    assert workflow is None