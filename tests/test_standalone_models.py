import unittest
from uuid import uuid4
import json
from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.session import Base
from app.db.models.user import User
from app.db.models.organization import Organization, OrganizationPlan
from app.db.models.workflow import Workflow
from app.db.models.task import Task, TaskStatus, TaskType
from app.db.models.log import BaseLog, WorkflowLog, TaskLog, LogStatus
from app.db.models.integration import Integration, IntegrationType, IntegrationStatus
from app.db.models.api_key import ApiKey
from app.db.models.audit import AuditLog, AuditActionType
from app.db.models.notification import Notification, NotificationType, NotificationChannel

# Setup in-memory SQLite for testing
engine = create_engine("sqlite:///:memory:", echo=False)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class TestModels(unittest.TestCase):
    """Test the database models"""

    @classmethod
    def setUpClass(cls):
        """Create all tables"""
        Base.metadata.create_all(bind=engine)

    def setUp(self):
        """Create a new database session for each test"""
        self.db = TestingSessionLocal()

    def tearDown(self):
        """Close the database session after each test"""
        self.db.close()

    def test_organization_creation(self):
        """Test creating an organization"""
        org = Organization(
            name="Test Org",
            slug="test-org",
            description="Test organization",
            plan=OrganizationPlan.PRO,
            max_workflows=50,
            max_tasks_per_workflow=100,
            is_active=True
        )
        self.db.add(org)
        self.db.commit()
        self.db.refresh(org)
        
        self.assertIsNotNone(org.id)
        self.assertEqual(org.name, "Test Org")
        self.assertEqual(org.slug, "test-org")
        self.assertEqual(org.plan, OrganizationPlan.PRO)
        self.assertEqual(org.max_workflows, 50)
        self.assertTrue(org.is_active)

    def test_user_creation(self):
        """Test creating a user"""
        # First create an organization
        org = Organization(name="User Test Org")
        self.db.add(org)
        self.db.commit()
        self.db.refresh(org)
        
        # Now create a user
        user = User(
            email="test@example.com",
            password_hash="hashed_password",
            name="Test User",
            org_id=org.id,
            is_admin=True,
            is_active=True
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        self.assertIsNotNone(user.id)
        self.assertEqual(user.email, "test@example.com")
        self.assertEqual(user.name, "Test User")
        self.assertEqual(user.org_id, org.id)
        self.assertTrue(user.is_admin)
        self.assertTrue(user.is_active)
        
    def test_workflow_creation(self):
        """Test creating a workflow"""
        # Create organization and user
        org = Organization(name="Workflow Test Org")
        self.db.add(org)
        self.db.commit()
        self.db.refresh(org)
        
        user = User(
            email="workflow@example.com",
            password_hash="hashed_password",
            name="Workflow User",
            org_id=org.id
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        # Create workflow
        workflow = Workflow(
            name="Test Workflow",
            description="A test workflow",
            user_id=user.id,
            org_id=org.id,
            schedule="0 9 * * *",  # Run at 9 AM every day
            is_active=True
        )
        self.db.add(workflow)
        self.db.commit()
        self.db.refresh(workflow)
        
        self.assertIsNotNone(workflow.id)
        self.assertEqual(workflow.name, "Test Workflow")
        self.assertEqual(workflow.user_id, user.id)
        self.assertEqual(workflow.org_id, org.id)
        self.assertEqual(workflow.schedule, "0 9 * * *")
        self.assertTrue(workflow.is_active)
        
    def test_task_creation(self):
        """Test creating a task"""
        # Create organization, user, and workflow
        org = Organization(name="Task Test Org")
        self.db.add(org)
        
        user = User(
            email="task@example.com",
            password_hash="hashed_password",
            name="Task User",
            org_id=org.id
        )
        self.db.add(user)
        
        workflow = Workflow(
            name="Task Test Workflow",
            user_id=user.id,
            org_id=org.id
        )
        self.db.add(workflow)
        self.db.commit()
        self.db.refresh(workflow)
        
        # Create task
        task = Task(
            name="API Call Task",
            description="Make an API call",
            workflow_id=workflow.id,
            type=TaskType.API_CALL,
            config={
                "url": "https://api.example.com/endpoint",
                "method": "POST",
                "headers": {"Content-Type": "application/json"},
                "body": {"key": "value"}
            },
            order_index=0,
            status=TaskStatus.PENDING,
            is_active=True,
            retry_delay=60,
            timeout=300
        )
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        
        self.assertIsNotNone(task.id)
        self.assertEqual(task.name, "API Call Task")
        self.assertEqual(task.workflow_id, workflow.id)
        self.assertEqual(task.type, TaskType.API_CALL)
        self.assertEqual(task.config["url"], "https://api.example.com/endpoint")
        self.assertEqual(task.config["method"], "POST")
        self.assertEqual(task.order_index, 0)
        self.assertEqual(task.status, TaskStatus.PENDING)
        self.assertEqual(task.retry_delay, 60)
        self.assertEqual(task.timeout, 300)
        
    def test_workflow_log_creation(self):
        """Test creating a workflow log"""
        # Create organization, user, and workflow
        org = Organization(name="Log Test Org")
        self.db.add(org)
        
        user = User(
            email="log@example.com",
            password_hash="hashed_password",
            name="Log User",
            org_id=org.id
        )
        self.db.add(user)
        
        workflow = Workflow(
            name="Log Test Workflow",
            user_id=user.id,
            org_id=org.id
        )
        self.db.add(workflow)
        self.db.commit()
        self.db.refresh(workflow)
        
        # Create workflow log
        workflow_log = WorkflowLog(
            workflow_id=workflow.id,
            status=LogStatus.SUCCESS,
            message="Workflow executed successfully",
            details={"execution_time": 1500, "steps": 5},
            duration=1500,
            trigger_type="manual",
            triggered_by=user.id
        )
        self.db.add(workflow_log)
        self.db.commit()
        self.db.refresh(workflow_log)
        
        self.assertIsNotNone(workflow_log.id)
        self.assertEqual(workflow_log.workflow_id, workflow.id)
        self.assertEqual(workflow_log.status, LogStatus.SUCCESS)
        self.assertEqual(workflow_log.message, "Workflow executed successfully")
        self.assertEqual(workflow_log.details["execution_time"], 1500)
        self.assertEqual(workflow_log.duration, 1500)
        self.assertEqual(workflow_log.trigger_type, "manual")
        self.assertEqual(workflow_log.triggered_by, user.id)
        self.assertIsNotNone(workflow_log.timestamp)
        
        # Test duration_formatted property
        self.assertTrue(workflow_log.duration_formatted.endswith("seconds"))
        self.assertEqual(workflow_log.duration_formatted, "1.50 seconds")
        
    def test_task_log_creation(self):
        """Test creating a task log"""
        # Create organization, user, workflow, and task
        org = Organization(name="Task Log Test Org")
        self.db.add(org)
        
        user = User(
            email="tasklog@example.com",
            password_hash="hashed_password",
            name="Task Log User",
            org_id=org.id
        )
        self.db.add(user)
        
        workflow = Workflow(
            name="Task Log Test Workflow",
            user_id=user.id,
            org_id=org.id
        )
        self.db.add(workflow)
        self.db.commit()
        self.db.refresh(workflow)
        
        task = Task(
            name="Task Log Test Task",
            workflow_id=workflow.id,
            type=TaskType.API_CALL,
            config={"url": "https://api.example.com"},
            order_index=0
        )
        self.db.add(task)
        
        # Create workflow log first
        workflow_log = WorkflowLog(
            workflow_id=workflow.id,
            status=LogStatus.SUCCESS,
            message="Workflow executed successfully"
        )
        self.db.add(workflow_log)
        self.db.commit()
        self.db.refresh(workflow_log)
        
        # Create task log
        task_log = TaskLog(
            task_id=task.id,
            workflow_log_id=workflow_log.id,
            status=LogStatus.SUCCESS,
            message="Task executed successfully",
            details={"response_code": 200},
            duration=500,
            task_output={"result": "success", "data": {"id": 123}}
        )
        self.db.add(task_log)
        self.db.commit()
        self.db.refresh(task_log)
        
        self.assertIsNotNone(task_log.id)
        self.assertEqual(task_log.task_id, task.id)
        self.assertEqual(task_log.workflow_log_id, workflow_log.id)
        self.assertEqual(task_log.status, LogStatus.SUCCESS)
        self.assertEqual(task_log.message, "Task executed successfully")
        self.assertEqual(task_log.details["response_code"], 200)
        self.assertEqual(task_log.duration, 500)
        self.assertEqual(task_log.task_output["result"], "success")
        self.assertEqual(task_log.task_output["data"]["id"], 123)
        
        # Test duration_formatted property
        self.assertTrue(task_log.duration_formatted.endswith("seconds"))
        self.assertEqual(task_log.duration_formatted, "0.50 seconds")


if __name__ == "__main__":
    unittest.main()