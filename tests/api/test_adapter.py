"""
API test adapter for Supabase integration.

This adapter handles test fixtures for both SQLAlchemy and Supabase backends.
"""
import os
import uuid
from typing import Dict, Any, Union, Optional

from sqlalchemy.orm import Session

from app.db.auth_adapter import auth
from app.db.crud.workflow import workflow as crud_workflow
from app.db.crud.workflow_supabase import workflow_supabase
from app.db.crud.task import task as crud_task
from app.db.crud.task_supabase import task_supabase
from app.schemas.user import UserCreate, User
from app.schemas.workflow import WorkflowCreate
from app.schemas.task import TaskCreate

# Determine which backend to use
USE_SUPABASE = os.environ.get("USE_SUPABASE", "").lower() == "true"
# If we're using SQLite for tests, always use the SQLAlchemy backend
USE_SQLITE_FOR_TESTS = os.environ.get("USE_SQLITE_FOR_TESTS", "").lower() == "true"

# When in test mode with SQLite, always use SQLAlchemy regardless of USE_SUPABASE
if USE_SQLITE_FOR_TESTS:
    USE_SUPABASE = False

class TestAdapter:
    """
    Test adapter for API tests that works with both SQLAlchemy and Supabase.
    """
    
    def create_test_user(self, db: Optional[Session], email: str, password: str, name: str) -> Union[Dict[str, Any], User]:
        """
        Create a test user.
        """
        user_in = UserCreate(
            email=email,
            password=password,
            name=name,
        )
        return auth.create(db, obj_in=user_in)
    
    def create_test_workflow(self, db: Optional[Session], name: str, description: str, 
                            is_active: bool, user_id: uuid.UUID, org_id: Optional[uuid.UUID] = None) -> Any:
        """
        Create a test workflow.
        """
        workflow_in = WorkflowCreate(
            name=name,
            description=description,
            is_active=is_active,
            org_id=org_id,
        )
        
        if USE_SUPABASE:
            return workflow_supabase.create_with_owner(db, obj_in=workflow_in, user_id=user_id)
        else:
            return crud_workflow.create_with_owner(db, obj_in=workflow_in, user_id=user_id)
    
    def create_test_task(self, db: Optional[Session], name: str, task_type: str, 
                        config: Dict[str, Any], order_index: int, workflow_id: uuid.UUID) -> Any:
        """
        Create a test task.
        """
        task_in = TaskCreate(
            name=name,
            type=task_type,
            config=config,
            order_index=order_index,
        )
        
        if USE_SUPABASE:
            return task_supabase.create_in_workflow(db, obj_in=task_in, workflow_id=workflow_id)
        else:
            return crud_task.create_in_workflow(db, obj_in=task_in, workflow_id=workflow_id)
    
    def get_id(self, obj: Any) -> uuid.UUID:
        """
        Get the ID from an object, handling both dict and model cases.
        """
        if isinstance(obj, dict):
            return uuid.UUID(obj["id"])
        return obj.id
    
    def get_email(self, obj: Any) -> str:
        """
        Get the email from an object, handling both dict and model cases.
        """
        if isinstance(obj, dict):
            return obj["email"]
        return obj.email
    
    def get_org_id(self, obj: Any) -> Optional[uuid.UUID]:
        """
        Get the org_id from an object, handling both dict and model cases.
        """
        if isinstance(obj, dict):
            org_id = obj.get("org_id")
            return uuid.UUID(org_id) if org_id else None
        return obj.org_id


# Create a singleton instance
test_adapter = TestAdapter()