from datetime import datetime
from typing import Dict, List, Any

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.orm import Session

from app.db.models.workflow import Workflow
from app.services.workflow_engine import WorkflowEngine


class SchedulerService:
    """
    Service responsible for managing scheduled workflows.
    """
    
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.scheduler.start()
        
    def schedule_workflow(self, workflow: Workflow) -> Dict:
        """
        Schedule a workflow based on its schedule property (cron expression).
        """
        if not workflow.schedule:
            return {"status": "error", "message": "Workflow has no schedule"}
        
        if not workflow.is_active:
            return {"status": "error", "message": "Workflow is not active"}
        
        # Add job to scheduler
        job = self.scheduler.add_job(
            func=WorkflowEngine.trigger_workflow,
            trigger=CronTrigger.from_crontab(workflow.schedule),
            args=[workflow.id, {}],
            id=f"workflow_{workflow.id}",
            replace_existing=True,
        )
        
        return {
            "status": "scheduled",
            "workflow_id": workflow.id,
            "schedule": workflow.schedule,
            "next_run": job.next_run_time.isoformat() if job.next_run_time else None,
        }
    
    def unschedule_workflow(self, workflow_id: str) -> Dict:
        """
        Remove a workflow from the scheduler.
        """
        job_id = f"workflow_{workflow_id}"
        
        try:
            self.scheduler.remove_job(job_id)
            return {"status": "unscheduled", "workflow_id": workflow_id}
        except:
            return {"status": "error", "message": "Job not found"}
    
    def initialize_from_database(self, db: Session) -> List[Dict]:
        """
        Load all active workflows with schedules from the database and schedule them.
        """
        results = []
        
        # Get all active workflows with schedules
        workflows = db.query(Workflow).filter(
            Workflow.is_active == True,
            Workflow.schedule.isnot(None)
        ).all()
        
        # Schedule each workflow
        for workflow in workflows:
            result = self.schedule_workflow(workflow)
            results.append(result)
        
        return results


# Create a singleton instance
scheduler_service = SchedulerService()