from typing import Dict, List, Optional, Any
from uuid import UUID
from datetime import datetime, timezone

from sqlalchemy.orm import Session
from app.core.celery_app import celery_app
from app.db.models.task import Task, TaskStatus, RetryStrategy
from app.db.models.workflow import Workflow
from app.services.logger import log_workflow_event, log_task_event
from app.utils.retry import RetryCalculator


class WorkflowEngine:
    """
    Service responsible for executing workflows.
    """
    
    @staticmethod
    def trigger_workflow(workflow_id: UUID, input_data: Optional[Dict] = None) -> Dict:
        """
        Trigger a workflow execution.
        """
        # Send task to Celery
        celery_app.send_task(
            "worker.tasks.execute_workflow",
            args=[str(workflow_id), input_data or {}],
            queue="high",
        )
        
        return {"status": "triggered", "workflow_id": workflow_id}
    
    @staticmethod
    async def execute_workflow(workflow: Workflow, input_data: Dict) -> Dict:
        """
        Execute a workflow with the given input data.
        """
        results = {}
        success = True
        
        # Log workflow start
        log_workflow_event(workflow.id, "Workflow execution started")
        
        # Execute tasks in order
        for task in workflow.tasks:
            task_result = await WorkflowEngine.execute_task(task, input_data, results)
            results[str(task.id)] = task_result
            
            if not task_result.get("success", False):
                success = False
                if not task.config.get("continue_on_fail", False):
                    # Stop workflow execution if task failed and continue_on_fail is not set
                    break
        
        # Log workflow completion
        if success:
            log_workflow_event(workflow.id, "Workflow execution completed successfully")
        else:
            log_workflow_event(workflow.id, "Workflow execution completed with errors")
            
        return {
            "workflow_id": str(workflow.id),
            "success": success,
            "results": results
        }
    
    @staticmethod
    async def execute_task(task: Task, input_data: Dict, workflow_results: Dict) -> Dict:
        """
        Execute a task with the given input data and previous workflow results.
        """
        try:
            # Update task status
            task.status = TaskStatus.RUNNING
            
            # Log task start
            log_task_event(task.id, "Task execution started")
            
            # Execute task based on type
            result = {}
            
            if task.type == "api_call":
                # Handle API call task
                result = await WorkflowEngine._execute_api_call_task(task, input_data, workflow_results)
            elif task.type == "github":
                # Handle GitHub task
                result = await WorkflowEngine._execute_github_task(task, input_data, workflow_results)
            elif task.type == "slack":
                # Handle Slack task
                result = await WorkflowEngine._execute_slack_task(task, input_data, workflow_results)
            elif task.type == "google_sheets":
                # Handle Google Sheets task
                result = await WorkflowEngine._execute_google_sheets_task(task, input_data, workflow_results)
            elif task.type == "condition":
                # Handle condition task
                result = await WorkflowEngine._execute_condition_task(task, input_data, workflow_results)
            elif task.type == "delay":
                # Handle delay task
                result = await WorkflowEngine._execute_delay_task(task, input_data, workflow_results)
            else:
                # Unsupported task type
                raise ValueError(f"Unsupported task type: {task.type}")
            
            # Update task status
            task.status = TaskStatus.SUCCESS
            
            # Log task completion
            log_task_event(task.id, "Task execution completed successfully")
            
            return {
                "task_id": str(task.id),
                "success": True,
                "result": result
            }
            
        except Exception as e:
            # Check if task should be retried
            should_retry = RetryCalculator.should_retry(task, e)
            
            if should_retry:
                # Update retry information
                task.retries += 1
                task.last_attempt_time = datetime.now(timezone.utc)
                task.next_retry_time = RetryCalculator.calculate_next_retry_time(task)
                task.status = TaskStatus.RETRY
                
                # Log retry information
                log_task_event(
                    task.id, 
                    f"Task execution failed, will retry ({task.retries}/{task.max_retries}): {str(e)}"
                )
                
                # Schedule retry using Celery
                celery_app.send_task(
                    "worker.tasks.retry_task",
                    args=[str(task.id)],
                    countdown=RetryCalculator.calculate_retry_delay(task),
                    queue="retry"
                )
                
                return {
                    "task_id": str(task.id),
                    "success": False,
                    "error": str(e),
                    "retry": True,
                    "retry_count": task.retries,
                    "next_retry": task.next_retry_time.isoformat() if task.next_retry_time else None
                }
            else:
                # Update task status
                task.status = TaskStatus.FAILED
                
                # Log task error
                log_task_event(task.id, f"Task execution failed (no retry): {str(e)}")
                
                return {
                    "task_id": str(task.id),
                    "success": False,
                    "error": str(e),
                    "retry": False
                }
    
    @staticmethod
    async def _execute_api_call_task(task: Task, input_data: Dict, workflow_results: Dict) -> Dict:
        """
        Execute an API call task.
        """
        # Make HTTP requests based on task config
        import httpx
        import asyncio
        
        config = task.config
        url = config.get("url")
        method = config.get("method", "GET").upper()
        headers = config.get("headers", {})
        params = config.get("params", {})
        data = config.get("data", {})
        json_data = config.get("json", {})
        timeout = config.get("timeout", 30.0)
        
        async with httpx.AsyncClient() as client:
            response = await client.request(
                method=method,
                url=url,
                params=params,
                headers=headers,
                data=data,
                json=json_data,
                timeout=timeout
            )
            
            return {
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "content": response.text,
                "json": response.json() if response.headers.get("content-type") == "application/json" else None
            }
    
    @staticmethod
    async def _execute_github_task(task: Task, input_data: Dict, workflow_results: Dict) -> Dict:
        """
        Execute a GitHub task.
        """
        from app.services.task_executor import TaskExecutor
        return await TaskExecutor.execute_github_task(task, input_data, workflow_results)
    
    @staticmethod
    async def _execute_slack_task(task: Task, input_data: Dict, workflow_results: Dict) -> Dict:
        """
        Execute a Slack task.
        """
        from app.services.task_executor import TaskExecutor
        return await TaskExecutor.execute_slack_task(task, input_data, workflow_results)
    
    @staticmethod
    async def _execute_google_sheets_task(task: Task, input_data: Dict, workflow_results: Dict) -> Dict:
        """
        Execute a Google Sheets task.
        """
        from app.services.task_executor import TaskExecutor
        return await TaskExecutor.execute_google_sheets_task(task, input_data, workflow_results)
    
    @staticmethod
    async def _execute_condition_task(task: Task, input_data: Dict, workflow_results: Dict) -> Dict:
        """
        Execute a condition task.
        """
        # Evaluate a simple condition
        config = task.config
        condition_type = config.get("type", "simple")
        result = False
        
        if condition_type == "simple":
            left_value = config.get("left_value")
            right_value = config.get("right_value")
            operator = config.get("operator", "equals")
            
            # Resolve values if they are references
            if isinstance(left_value, str) and left_value.startswith("{{") and left_value.endswith("}}"):
                from app.services.task_executor import TaskExecutor
                left_value = TaskExecutor._replace_placeholders(left_value, input_data, workflow_results)
            
            if isinstance(right_value, str) and right_value.startswith("{{") and right_value.endswith("}}"):
                from app.services.task_executor import TaskExecutor
                right_value = TaskExecutor._replace_placeholders(right_value, input_data, workflow_results)
            
            # Evaluate condition
            if operator == "equals":
                result = left_value == right_value
            elif operator == "not_equals":
                result = left_value != right_value
            elif operator == "greater_than":
                result = left_value > right_value
            elif operator == "less_than":
                result = left_value < right_value
            elif operator == "contains":
                result = right_value in left_value if isinstance(left_value, str) else False
            
        return {
            "result": result,
            "message": "Condition evaluated"
        }
    
    @staticmethod
    async def _execute_delay_task(task: Task, input_data: Dict, workflow_results: Dict) -> Dict:
        """
        Execute a delay task.
        """
        # Add a delay
        import asyncio
        
        config = task.config
        seconds = config.get("seconds", 1)
        
        # Sleep for the specified number of seconds
        await asyncio.sleep(seconds)
        
        return {
            "seconds": seconds,
            "message": f"Delayed execution for {seconds} seconds"
        }
        
    @staticmethod
    async def retry_task(task_id: UUID, db: Session) -> Dict:
        """
        Retry a failed task.
        """
        from app.db.session import get_db
        from app.db.crud.task import get_task_by_id
        
        # Get task from database
        task = get_task_by_id(db, task_id)
        if not task:
            log_task_event(task_id, f"Task not found for retry: {task_id}")
            return {"success": False, "error": "Task not found"}
            
        # Check if the task is in a retryable state
        if task.status != TaskStatus.RETRY:
            log_task_event(task_id, f"Task not in retry state: {task.status}")
            return {"success": False, "error": f"Task not in retry state: {task.status}"}
            
        # Get workflow data
        workflow = task.workflow
        
        # Get workflow input data
        # TODO: We need to store the workflow input data somewhere
        input_data = {}
        
        # Get workflow results up to this task
        # TODO: We need to store the workflow results somewhere
        workflow_results = {}
        
        # Log retry attempt
        log_task_event(task_id=task_id, message=f"Retrying task (attempt {task.retries}/{task.max_retries})")
        
        # Execute the task
        return await WorkflowEngine.execute_task(task, input_data, workflow_results)