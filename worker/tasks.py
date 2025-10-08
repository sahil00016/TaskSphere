import time
from typing import Dict, Optional, Any

from worker.celery_config import celery_app
from sqlalchemy.orm import Session

from app.db.models.task import Task
from app.db.models.workflow import Workflow
from app.db.session import SessionLocal
from app.services.workflow_engine import WorkflowEngine
from app.services.logger import log_workflow_event, log_task_event


@celery_app.task(name="worker.tasks.execute_workflow")
def execute_workflow(workflow_id: str, input_data: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Celery task to execute a workflow.
    """
    # Create database session
    db = SessionLocal()
    
    try:
        # Get workflow
        workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
        if not workflow:
            return {
                "status": "error",
                "message": f"Workflow with ID {workflow_id} not found"
            }
        
        # Execute workflow
        import asyncio
        result = asyncio.run(WorkflowEngine.execute_workflow(workflow, input_data or {}))
        
        # Return result
        return {
            "status": "success",
            "workflow_id": workflow_id,
            "result": result
        }
        
    except Exception as e:
        # Log error
        log_workflow_event(
            workflow_id=workflow_id,
            message=f"Workflow execution failed: {str(e)}",
            status="FAILED",
            error_message=str(e),
            details={"exception": str(e)},
            trigger_type="worker"
        )
        
        # Return error
        return {
            "status": "error",
            "workflow_id": workflow_id,
            "error": str(e)
        }
        
    finally:
        # Close database session
        db.close()


@celery_app.task(name="worker.tasks.execute_task")
def execute_task(task_id: str, input_data: Optional[Dict] = None, workflow_results: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Celery task to execute a single task.
    """
    # Create database session
    db = SessionLocal()
    
    try:
        # Get task
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            return {
                "status": "error",
                "message": f"Task with ID {task_id} not found"
            }
        
        # Execute task
        import asyncio
        result = asyncio.run(WorkflowEngine.execute_task(task, input_data or {}, workflow_results or {}))
        
        # Return result
        return {
            "status": "success",
            "task_id": task_id,
            "result": result
        }
        
    except Exception as e:
        # Log error
        log_task_event(
            task_id=task_id,
            message=f"Task execution failed: {str(e)}",
            status="FAILED",
            error_message=str(e)
        )
        
        # Return error
        return {
            "status": "error",
            "task_id": task_id,
            "error": str(e)
        }
        
    finally:
        # Close database session
        db.close()