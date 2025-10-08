import uuid
from datetime import datetime

from sqlalchemy import Column, String, UUID, ForeignKey, DateTime, Boolean, Integer, Text
from sqlalchemy.orm import relationship

from app.db.session import Base


class Workflow(Base):
    __tablename__ = "workflows"

    id = Column(UUID, primary_key=True, index=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey("users.id"))
    org_id = Column(UUID, ForeignKey("organizations.id"))
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    schedule = Column(String, nullable=True)  # Cron expression for scheduling
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="workflows")
    organization = relationship("Organization", back_populates="workflows")
    tasks = relationship("Task", back_populates="workflow", order_by="Task.order_index")
    logs = relationship("WorkflowLog", back_populates="workflow")

    def __repr__(self):
        return f"<Workflow {self.name}>"