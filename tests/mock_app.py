"""
Mock module for testing the test structure.
"""
import uuid
from datetime import datetime
from typing import List, Optional

# Mock database models
class User:
    def __init__(self, id=None, email=None, name=None, password_hash=None, org_id=None):
        self.id = id or uuid.uuid4()
        self.email = email or "user@example.com"
        self.name = name or "Test User"
        self.password_hash = password_hash or "hash"
        self.org_id = org_id
        self.is_active = True
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

class Organization:
    def __init__(self, id=None, name=None):
        self.id = id or uuid.uuid4()
        self.name = name or "Test Organization"
        self.slug = name.lower().replace(" ", "-") if name else "test-organization"
        self.is_active = True
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        self.users = []

class Workflow:
    def __init__(self, id=None, name=None, description=None, user_id=None, org_id=None):
        self.id = id or uuid.uuid4()
        self.name = name or "Test Workflow"
        self.description = description or "Test workflow description"
        self.user_id = user_id
        self.org_id = org_id
        self.is_active = True
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        self.tasks = []
        self.user = None
        self.organization = None

class Task:
    def __init__(self, id=None, name=None, description=None, workflow_id=None, type=None, config=None, order_index=None):
        self.id = id or uuid.uuid4()
        self.name = name or "Test Task"
        self.description = description or "Test task description"
        self.workflow_id = workflow_id
        self.type = type or "webhook"
        self.config = config or {"url": "https://example.com", "method": "GET"}
        self.order_index = order_index or 0
        self.is_active = True
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        self.workflow = None

class WorkflowLog:
    def __init__(self, id=None, workflow_id=None, status=None, message=None):
        self.id = id or uuid.uuid4()
        self.workflow_id = workflow_id
        self.status = status or "success"
        self.message = message or "Workflow executed successfully"
        self.created_at = datetime.utcnow()

# Mock session class
class MockSession:
    def __init__(self):
        self.added = []
        self.deleted = []
        self.committed = False
        self.rolled_back = False
        self._query_results = {}
        
    def add(self, obj):
        self.added.append(obj)
        
    def delete(self, obj):
        self.deleted.append(obj)
        
    def commit(self):
        self.committed = True
        
    def rollback(self):
        self.rolled_back = True
        
    def close(self):
        pass
        
    def refresh(self, obj):
        pass
    
    def query(self, model):
        return MockQuery(self, model)
    
    def set_query_result(self, model, result):
        self._query_results[model] = result
        
    def get_query_result(self, model):
        return self._query_results.get(model, [])

class MockQuery:
    def __init__(self, session, model):
        self.session = session
        self.model = model
        self._filter_conditions = []
        
    def filter(self, condition):
        self._filter_conditions.append(condition)
        return self
        
    def first(self):
        results = self.session.get_query_result(self.model)
        return results[0] if results else None
        
    def all(self):
        return self.session.get_query_result(self.model)

# Mock service classes
class WorkflowEngine:
    def validate_workflow(self, workflow):
        if not workflow.is_active:
            raise WorkflowValidationError("Workflow is not active")
        if not workflow.tasks:
            raise WorkflowValidationError("Workflow has no tasks")
        for task in workflow.tasks:
            if not task.is_active:
                raise WorkflowValidationError("Workflow contains inactive tasks")
        return True
    
    def execute_workflow(self, workflow, db_session):
        result = {"status": "success", "tasks": []}
        context = WorkflowExecutionContext()
        
        for task in workflow.tasks:
            task_result = self._execute_task(task, context)
            result["tasks"].append(task_result)
            
            if task_result.get("status") == "error":
                result["status"] = "error"
                result["error"] = task_result.get("error", "Unknown error")
                break
                
        # Log the execution
        log = WorkflowLog(
            workflow_id=workflow.id,
            status=result["status"],
            message=f"Workflow execution {result['status']}"
        )
        db_session.add(log)
        
        return result
    
    def _execute_task(self, task, context):
        # Mock task execution
        if task.type == "webhook":
            return {"status": "success", "result": {"status_code": 200}}
        elif task.type == "api_call":
            return {"status": "success", "result": {"data": {"message": "API call succeeded"}}}
        else:
            return {"status": "success", "result": {"message": f"Task {task.type} executed"}}
    
    def trigger_workflow(self, workflow, db_session):
        self.validate_workflow(workflow)
        return self.execute_workflow(workflow, db_session)

class WorkflowExecutionContext:
    def __init__(self):
        self._results = {}
    
    def add_result(self, task_id, result):
        self._results[str(task_id)] = result
    
    def get_result(self, task_id):
        return self._results.get(str(task_id))
    
    @property
    def task_results(self):
        return self._results

class WorkflowValidationError(Exception):
    pass

# Integration client mocks
class GitHubClient:
    def __init__(self, access_token=None, repo_owner=None, repo_name=None):
        self.access_token = access_token or "test_token"
        self.repo_owner = repo_owner or "test_owner"
        self.repo_name = repo_name or "test_repo"
    
    def get_repository_info(self):
        return {
            "id": 12345,
            "name": self.repo_name,
            "full_name": f"{self.repo_owner}/{self.repo_name}"
        }
    
    def list_issues(self):
        return [
            {"number": 1, "title": "Issue 1", "state": "open"},
            {"number": 2, "title": "Issue 2", "state": "closed"}
        ]
    
    def create_issue(self, title, body, labels=None):
        return {
            "number": 3,
            "title": title,
            "body": body,
            "state": "open",
            "labels": labels or []
        }

class SlackClient:
    def __init__(self, api_token=None, channel=None):
        if api_token and not api_token.startswith(("xoxb-", "xoxp-")):
            raise ValueError("Invalid Slack API token format")
        self.api_token = api_token or "xoxb-test-token"
        self.channel = channel or "#general"
    
    def post_message(self, text):
        return {
            "ok": True,
            "channel": "C1234567890",
            "ts": "1234567890.123456"
        }
    
    def post_message_with_blocks(self, blocks):
        return {
            "ok": True,
            "channel": "C1234567890",
            "ts": "1234567890.123456"
        }

class GoogleSheetsClient:
    def __init__(self, credentials=None, spreadsheet_id=None):
        self.credentials = credentials or {"token": "test_token"}
        self.spreadsheet_id = spreadsheet_id or "1ABC123def456_789XYZ"
    
    def _get_service(self):
        return None
    
    def get_spreadsheet_info(self):
        return {
            "spreadsheetId": self.spreadsheet_id,
            "properties": {"title": "Test Spreadsheet"},
            "sheets": [
                {"properties": {"sheetId": 0, "title": "Sheet1"}}
            ]
        }
    
    def get_values(self, range):
        return {
            "range": range,
            "values": [["Header"], ["Value"]]
        }