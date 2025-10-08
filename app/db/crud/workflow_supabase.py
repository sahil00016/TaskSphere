"""
CRUD operations for workflows using Supabase adapter.
"""

from typing import Any, Dict, List, Optional, Union
from uuid import UUID

from sqlalchemy.orm import Session

from app.db.supabase_adapter import DatabaseAdapter
from app.db.models.workflow import Workflow
from app.schemas.workflow import WorkflowCreate, WorkflowUpdate


class CRUDWorkflowSupabase:
    """
    CRUD operations for workflows using Supabase adapter.
    """
    def __init__(self):
        self.table_name = "workflows"
        
    def get_by_user(self, db: Optional[Session], *, user_id: UUID, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get all workflows for a specific user.
        """
        adapter = DatabaseAdapter(db)
        workflows = adapter.list_items(
            table=self.table_name,
            filters={"user_id": str(user_id)},
            limit=limit,
        )
        # Apply skip manually if needed
        if skip > 0:
            workflows = workflows[skip:]
        return workflows
    
    def get_by_org(self, db: Optional[Session], *, org_id: UUID, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get all workflows for a specific organization.
        """
        adapter = DatabaseAdapter(db)
        workflows = adapter.list_items(
            table=self.table_name,
            filters={"org_id": str(org_id)},
            limit=limit,
        )
        # Apply skip manually if needed
        if skip > 0:
            workflows = workflows[skip:]
        return workflows
    
    def get_by_user_and_id(self, db: Optional[Session], *, user_id: UUID, workflow_id: UUID) -> Optional[Dict[str, Any]]:
        """
        Get a workflow by ID for a specific user.
        """
        adapter = DatabaseAdapter(db)
        # First get the workflow
        workflow = adapter.get_item(self.table_name, str(workflow_id))
        # Then check if it belongs to the user
        if workflow and workflow.get("user_id") == str(user_id):
            return workflow
        return None
    
    def create_with_owner(self, db: Optional[Session], *, obj_in: WorkflowCreate, user_id: UUID) -> Dict[str, Any]:
        """
        Create a new workflow with the owner user ID.
        """
        adapter = DatabaseAdapter(db)
        
        # Convert Pydantic model to dict and add user_id
        workflow_data = obj_in.model_dump(exclude_none=True)
        workflow_data["user_id"] = str(user_id)
        
        # Convert UUID to string to make it JSON serializable
        if "org_id" in workflow_data and workflow_data["org_id"] is not None:
            workflow_data["org_id"] = str(workflow_data["org_id"])
        
        # Ensure default values
        workflow_data["is_active"] = workflow_data.get("is_active", True)
        
        # Note: We no longer need to remove fields explicitly since the DatabaseAdapter
        # now automatically filters out fields that don't exist in the schema
        
        # Create the workflow
        created_workflow = adapter.create_item(self.table_name, workflow_data)
        return created_workflow
    
    def get(self, db: Optional[Session], *, id: UUID) -> Optional[Dict[str, Any]]:
        """
        Get a workflow by ID.
        """
        adapter = DatabaseAdapter(db)
        return adapter.get_item(self.table_name, str(id))
    
    def get_multi(self, db: Optional[Session], *, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get multiple workflows.
        """
        adapter = DatabaseAdapter(db)
        workflows = adapter.list_items(self.table_name, limit=limit)
        if skip > 0:
            workflows = workflows[skip:]
        return workflows
    
    def create(self, db: Optional[Session], *, obj_in: Union[WorkflowCreate, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Create a new workflow.
        """
        adapter = DatabaseAdapter(db)
        
        if isinstance(obj_in, dict):
            workflow_data = obj_in
        else:
            workflow_data = obj_in.model_dump()
            
        return adapter.create_item(self.table_name, workflow_data)
    
    def update(self, db: Optional[Session], *, db_obj: Dict[str, Any], obj_in: Union[WorkflowUpdate, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Update a workflow.
        """
        adapter = DatabaseAdapter(db)
        
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)
            
        workflow_id = db_obj.get("id")
        if not workflow_id:
            raise ValueError("Workflow has no ID")
            
        return adapter.update_item(self.table_name, workflow_id, update_data)
    
    def remove(self, db: Optional[Session], *, id: UUID) -> bool:
        """
        Remove a workflow.
        """
        adapter = DatabaseAdapter(db)
        return adapter.delete_item(self.table_name, str(id))


# Create a singleton instance
workflow_supabase = CRUDWorkflowSupabase()