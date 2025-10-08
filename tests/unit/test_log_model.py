"""Test for the WorkflowLog model"""
import pytest
import uuid
import json
from datetime import datetime

from app.db.models.log import WorkflowLog, LogStatus


def test_workflow_log_creation(db, test_workflow):
    """
    Test creating a new workflow log.
    """
    # Create a workflow log
    log = WorkflowLog(
        workflow_id=test_workflow.id,
        status=LogStatus.SUCCESS,
        message="Workflow completed successfully",
        details={"execution_time": 1500, "steps": 3},
        duration=1500,
        trigger_type="manual"
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    
    # Check that the log was created
    assert log.id is not None
    assert log.workflow_id == test_workflow.id
    assert log.status == LogStatus.SUCCESS
    assert log.message == "Workflow completed successfully"
    assert log.details["execution_time"] == 1500
    assert log.duration == 1500
    assert log.trigger_type == "manual"


def test_workflow_log_relationships(db, test_workflow):
    """
    Test workflow log relationships.
    """
    # Create a workflow log
    log = WorkflowLog(
        workflow_id=test_workflow.id,
        status=LogStatus.INFO,
        message="Testing relationships"
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    
    # Check workflow relationship
    assert log.workflow is not None
    assert log.workflow.id == test_workflow.id


def test_workflow_log_duration_formatted(db, test_workflow):
    """
    Test the workflow log duration_formatted property.
    """
    # Create logs with different durations
    logs = [
        # Seconds
        WorkflowLog(
            workflow_id=test_workflow.id,
            status=LogStatus.SUCCESS,
            message="Short workflow",
            duration=500  # 500 milliseconds = 0.5 seconds
        ),
        # Minutes
        WorkflowLog(
            workflow_id=test_workflow.id,
            status=LogStatus.SUCCESS,
            message="Medium workflow",
            duration=120000  # 120000 milliseconds = 2 minutes
        ),
        # Hours
        WorkflowLog(
            workflow_id=test_workflow.id,
            status=LogStatus.SUCCESS,
            message="Long workflow",
            duration=3600000  # 3600000 milliseconds = 1 hour
        )
    ]
    
    for log in logs:
        db.add(log)
    
    db.commit()
    
    for log in logs:
        db.refresh(log)
    
    # Check formatted durations
    assert logs[0].duration_formatted.endswith("seconds")
    assert float(logs[0].duration_formatted.split()[0]) == 0.50
    
    assert logs[1].duration_formatted.endswith("minutes")
    assert float(logs[1].duration_formatted.split()[0]) == 2.00
    
    assert logs[2].duration_formatted.endswith("hours")
    assert float(logs[2].duration_formatted.split()[0]) == 1.00