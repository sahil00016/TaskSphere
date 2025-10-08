"""
CRUD operations for tasks using the Supabase adapter.
"""

from typing import Any, Dict, List, Optional, Union
from uuid import UUID

from sqlalchemy.orm import Session

from app.db.supabase_adapter import DatabaseAdapter
from app.db.crud.base import CRUDBase
from app.db.models.task import Task, TaskType
from app.schemas.task import TaskCreate, TaskUpdate


class CRUDTaskSupabase:
    """
    CRUD operations for tasks using Supabase adapter.
    """
    def __init__(self):
        self.table_name = "tasks"
        
    def get_by_workflow(self, db: Optional[Session], *, workflow_id: UUID, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get all tasks for a specific workflow.
        """
        adapter = DatabaseAdapter(db)
        # Adapt the SQL query to Supabase filtering
        tasks = adapter.list_items(
            table=self.table_name,
            filters={"workflow_id": str(workflow_id)},
            limit=limit,
            # Supabase doesn't directly support skip/offset through the adapter yet
            # But we could implement it in the adapter if needed
        )
        # Sort by order_index (since we can't do it in the query)
        tasks.sort(key=lambda x: x.get("order_index", 0))
        # Apply skip manually if needed
        if skip > 0:
            tasks = tasks[skip:]
        return tasks
    
    def get_by_workflow_and_id(self, db: Optional[Session], *, workflow_id: UUID, task_id: UUID) -> Optional[Dict[str, Any]]:
        """
        Get a task by ID for a specific workflow.
        """
        adapter = DatabaseAdapter(db)
        # First get the task
        task = adapter.get_item(self.table_name, str(task_id))
        # Then check if it belongs to the workflow
        if task and task.get("workflow_id") == str(workflow_id):
            return task
        return None
    
    def create_in_workflow(self, db: Optional[Session], *, obj_in: Union[TaskCreate, Dict[str, Any]], workflow_id: UUID) -> Dict[str, Any]:
        """
        Create a new task within a workflow.
        """
        adapter = DatabaseAdapter(db)
        
        # Print the exact fields we're receiving for debugging
        if hasattr(obj_in, "model_dump"):
            print(f"DEBUG: Received TaskCreate object with fields: {obj_in.model_dump().keys()}")
        else:
            print(f"DEBUG: Received dict object with fields: {obj_in.keys()}")
        
        # Get the highest current order_index in the workflow
        tasks = adapter.list_items(
            table=self.table_name,
            filters={"workflow_id": str(workflow_id)},
        )
        
        # Set new task to be at the end of the workflow
        new_order_index = 0
        if tasks:
            order_indices = [task.get("order_index", 0) for task in tasks]
            new_order_index = max(order_indices) + 1 if order_indices else 0
        
        # Convert input to dict if it's a Pydantic model
        if hasattr(obj_in, "model_dump"):
            task_data = obj_in.model_dump()
        else:
            task_data = dict(obj_in)  # Create a copy of the dict
        
        # Add workflow_id
        task_data["workflow_id"] = str(workflow_id)
        
        # Set order_index if not provided
        if "order_index" not in task_data:
            task_data["order_index"] = new_order_index
        
        # Convert UUID to string to make it JSON serializable
        if "user_id" in task_data and task_data["user_id"] is not None:
            task_data["user_id"] = str(task_data["user_id"])
        
        # Ensure default values for valid fields in the schema
        task_data["is_active"] = task_data.get("is_active", True)
        
        # Note: We no longer need to remove fields explicitly since the DatabaseAdapter 
        # now automatically filters out fields that don't exist in the schema
        
        # Create the task
        created_task = adapter.create_item(self.table_name, task_data)
        return created_task
    
    def get(self, db: Optional[Session], *, id: UUID) -> Optional[Dict[str, Any]]:
        """
        Get a task by ID.
        """
        adapter = DatabaseAdapter(db)
        return adapter.get_item(self.table_name, str(id))
    
    def get_multi(self, db: Optional[Session], *, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get multiple tasks.
        """
        adapter = DatabaseAdapter(db)
        tasks = adapter.list_items(self.table_name, limit=limit)
        if skip > 0:
            tasks = tasks[skip:]
        return tasks
    
    def create(self, db: Optional[Session], *, obj_in: Union[TaskCreate, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Create a new task.
        """
        adapter = DatabaseAdapter(db)
        
        if isinstance(obj_in, dict):
            task_data = obj_in
        else:
            task_data = obj_in.model_dump()
            
        return adapter.create_item(self.table_name, task_data)
    
    def update(self, db: Optional[Session], *, db_obj: Dict[str, Any], obj_in: Union[TaskUpdate, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Update a task.
        """
        adapter = DatabaseAdapter(db)
        
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)
            
        task_id = db_obj.get("id")
        if not task_id:
            raise ValueError("Task has no ID")
            
        return adapter.update_item(self.table_name, task_id, update_data)
    
    def remove(self, db: Optional[Session], *, id: UUID) -> bool:
        """
        Remove a task.
        """
        adapter = DatabaseAdapter(db)
        return adapter.delete_item(self.table_name, str(id))


# Create a singleton instance
task_supabase = CRUDTaskSupabase()