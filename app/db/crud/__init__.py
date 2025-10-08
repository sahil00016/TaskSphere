from app.db.crud.base import CRUDBase
from app.db.crud.user import user
from app.db.crud.workflow import workflow
from app.db.crud.task import task

# Export all CRUD instances
__all__ = ["user", "workflow", "task"]