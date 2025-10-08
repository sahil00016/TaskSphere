import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import Column, String, UUID, DateTime, Enum as SQLEnum, Boolean, Integer, Text
from sqlalchemy.orm import relationship

from app.db.session import Base


class OrganizationPlan(str, Enum):
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(UUID, primary_key=True, index=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    slug = Column(String, unique=True, index=True)
    description = Column(Text, nullable=True)
    plan = Column(SQLEnum(OrganizationPlan), default=OrganizationPlan.FREE)
    max_workflows = Column(Integer, default=5)
    max_tasks_per_workflow = Column(Integer, default=10)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    users = relationship("User", back_populates="organization")
    workflows = relationship("Workflow", back_populates="organization")
    integrations = relationship("Integration", back_populates="organization")

    def __repr__(self):
        return f"<Organization {self.name}>"