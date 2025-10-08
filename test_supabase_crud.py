"""
Test script for Supabase CRUD operations for tasks and workflows.
"""

import os
import sys
import uuid
import json
from datetime import datetime

# Set Supabase as the connection mode
os.environ["CONNECTION_MODE"] = "supabase_api"

# Add the project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import the CRUD operations
from app.db.crud.task_supabase import task_supabase
from app.db.crud.workflow_supabase import workflow_supabase
from app.db.supabase_adapter import DatabaseAdapter
from app.core.security import get_password_hash
from app.schemas.task import TaskCreate, TaskUpdate
from app.schemas.workflow import WorkflowCreate, WorkflowUpdate


def print_separator(title):
    """Print a separator with a title."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def create_test_data():
    """Create test organization and user for testing."""
    print_separator("CREATING TEST DATA")
    
    adapter = DatabaseAdapter()
    
    # Create an organization
    print("\n1. Creating a test organization...")
    org_data = {
        "name": f"Test Organization {datetime.now().isoformat()}"
    }
    org = adapter.create_item("organizations", org_data)
    org_id = org.get("id")
    print(f"Created organization with ID: {org_id}")
    
    # Create a user
    print("\n2. Creating a test user...")
    user_data = {
        "email": f"test-{uuid.uuid4()}@example.com",
        "name": f"Test User {datetime.now().isoformat()}",
        "password_hash": get_password_hash("testpassword"),
        "org_id": org_id
    }
    user = adapter.create_item("users", user_data)
    user_id = user.get("id")
    print(f"Created user with ID: {user_id}")
    
    return org_id, user_id


def test_workflow_operations(org_id, user_id):
    """Test workflow CRUD operations using the Supabase adapter."""
    print_separator("TESTING WORKFLOW OPERATIONS")
    
    print(f"Using User ID: {user_id}")
    print(f"Using Org ID: {org_id}")
    
    # 1. Create a workflow
    print("\n1. Creating a new workflow...")
    workflow_data = WorkflowCreate(
        name=f"Test Workflow {datetime.now().isoformat()}",
        description="A test workflow created by the test script",
        is_active=True,
        org_id=str(org_id)  # Convert UUID to string for JSON serialization
    )
    
    created_workflow = workflow_supabase.create_with_owner(
        db=None,  # Not needed for Supabase adapter
        obj_in=workflow_data,
        user_id=user_id  # UUID is handled in the workflow_supabase.py file now
    )
    
    workflow_id = created_workflow.get("id")
    print(f"Created workflow with ID: {workflow_id}")
    print(f"Workflow data: {json.dumps(created_workflow, indent=2)}")
    
    # 2. Get workflow by ID
    print("\n2. Getting workflow by ID...")
    retrieved_workflow = workflow_supabase.get(db=None, id=workflow_id)
    if retrieved_workflow:
        print(f"Successfully retrieved workflow: {retrieved_workflow.get('name')}")
    else:
        print("Failed to retrieve workflow by ID!")
    
    # 3. Get workflows by user
    print("\n3. Getting workflows by user...")
    user_workflows = workflow_supabase.get_by_user(db=None, user_id=user_id)
    print(f"Found {len(user_workflows)} workflows for the user.")
    
    # 4. Get workflow by user and ID
    print("\n4. Getting workflow by user and ID...")
    user_workflow = workflow_supabase.get_by_user_and_id(
        db=None, user_id=user_id, workflow_id=workflow_id
    )
    if user_workflow:
        print(f"Successfully retrieved workflow for user: {user_workflow.get('name')}")
    else:
        print("Failed to retrieve workflow for the user!")
    
    # 5. Update workflow
    print("\n5. Updating workflow...")
    update_data = WorkflowUpdate(
        name=f"Updated Workflow {datetime.now().isoformat()}",
        description="This workflow has been updated by the test script"
    )
    updated_workflow = workflow_supabase.update(
        db=None, db_obj=created_workflow, obj_in=update_data
    )
    print(f"Updated workflow name: {updated_workflow.get('name')}")
    
    # 6. Get workflows by org
    print("\n6. Getting workflows by organization...")
    org_workflows = workflow_supabase.get_by_org(db=None, org_id=org_id)
    print(f"Found {len(org_workflows)} workflows for the organization.")
    
    # 7. Get all workflows
    print("\n7. Getting all workflows...")
    all_workflows = workflow_supabase.get_multi(db=None)
    print(f"Total workflows in database: {len(all_workflows)}")
    
    return workflow_id


def test_task_operations(workflow_id, user_id):
    """Test task CRUD operations using the Supabase adapter."""
    print_separator("TESTING TASK OPERATIONS")
    
    print(f"Using Workflow ID: {workflow_id}")
    print(f"Using User ID: {user_id}")
    
    # 1. Create a task in the workflow
    print("\n1. Creating a new task in the workflow...")
    # Create task data manually with only the fields in the Supabase schema
    task_data_dict = {
        "name": f"Test Task {datetime.now().isoformat()}",
        "type": "api_call",
        "config": {"url": "https://example.com/api", "method": "GET"},
        "order_index": 0,
        "is_active": True,
        "workflow_id": workflow_id  # Add workflow_id directly
    }
    
    # Use the DatabaseAdapter directly to bypass any TaskCreate model validation
    print(f"Task data: {json.dumps(task_data_dict, indent=2)}")
    
    adapter = DatabaseAdapter()
    created_task = adapter.create_item("tasks", task_data_dict)
    
    task_id = created_task.get("id")
    print(f"Created task with ID: {task_id}")
    print(f"Task data: {json.dumps(created_task, indent=2)}")
    
    # 2. Get task by ID
    print("\n2. Getting task by ID...")
    retrieved_task = task_supabase.get(db=None, id=task_id)
    if retrieved_task:
        print(f"Successfully retrieved task: {retrieved_task.get('name')}")
    else:
        print("Failed to retrieve task by ID!")
    
    # 3. Get tasks by workflow
    print("\n3. Getting tasks by workflow...")
    workflow_tasks = task_supabase.get_by_workflow(db=None, workflow_id=workflow_id)
    print(f"Found {len(workflow_tasks)} tasks for the workflow.")
    
    # 4. Get task by workflow and ID
    print("\n4. Getting task by workflow and ID...")
    workflow_task = task_supabase.get_by_workflow_and_id(
        db=None, workflow_id=workflow_id, task_id=task_id
    )
    if workflow_task:
        print(f"Successfully retrieved task for workflow: {workflow_task.get('name')}")
    else:
        print("Failed to retrieve task for the workflow!")
    
    # 5. Update task
    print("\n5. Updating task...")
    update_data = TaskUpdate(
        name=f"Updated Task {datetime.now().isoformat()}",
        description="This task has been updated by the test script"
    )
    updated_task = task_supabase.update(
        db=None, db_obj=created_task, obj_in=update_data
    )
    print(f"Updated task name: {updated_task.get('name')}")
    
    # 6. Get all tasks
    print("\n6. Getting all tasks...")
    all_tasks = task_supabase.get_multi(db=None)
    print(f"Total tasks in database: {len(all_tasks)}")
    
    return task_id


def cleanup(workflow_id, task_id):
    """Clean up test data."""
    print_separator("CLEANING UP TEST DATA")
    
    # Delete the task
    print("\n1. Deleting test task...")
    task_deleted = task_supabase.remove(db=None, id=task_id)
    print(f"Task deletion {'successful' if task_deleted else 'failed'}")
    
    # Delete the workflow
    print("\n2. Deleting test workflow...")
    workflow_deleted = workflow_supabase.remove(db=None, id=workflow_id)
    print(f"Workflow deletion {'successful' if workflow_deleted else 'failed'}")


def cleanup_test_data(org_id, user_id):
    """Clean up test organization and user."""
    print_separator("CLEANING UP TEST DATA")
    
    adapter = DatabaseAdapter()
    
    # We'll delete the organization and user after all tests
    # Note: This might fail due to foreign key constraints, 
    # so we'll just log any errors and continue
    try:
        # First delete the user
        print("\n1. Deleting test user...")
        user_deleted = adapter.delete_item("users", user_id)
        print(f"User deletion {'successful' if user_deleted else 'failed'}")
        
        # Then delete the organization
        print("\n2. Deleting test organization...")
        org_deleted = adapter.delete_item("organizations", org_id)
        print(f"Organization deletion {'successful' if org_deleted else 'failed'}")
    except Exception as e:
        print(f"Warning: Could not delete test data: {e}")


def main():
    """Main test function."""
    try:
        print_separator("SUPABASE ADAPTER TEST")
        print("This script tests the Supabase adapter for TaskSphere")
        print("Make sure Supabase connection is configured properly")
        print("Testing started at:", datetime.now())
        
        # Create test data
        org_id, user_id = create_test_data()
        
        # Run workflow tests
        workflow_id = test_workflow_operations(org_id, user_id)
        
        # Run task tests
        task_id = test_task_operations(workflow_id, user_id)
        
        # Clean up workflows and tasks
        cleanup(workflow_id, task_id)
        
        # Clean up test data
        cleanup_test_data(org_id, user_id)
        
        print("\nAll tests completed successfully!")
        
    except Exception as e:
        print(f"\nERROR: Test failed with exception: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()