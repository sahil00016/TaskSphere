import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import Column, String, UUID, ForeignKey, DateTime, Enum as SQLEnum, JSON, Text
from sqlalchemy.orm import relationship

from app.db.session import Base


class AuditActionType(str, Enum):
    """Types of actions that can be audited"""
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    LOGOUT = "logout"
    ACCESS = "access"
    EXECUTE = "execute"
    API_ACCESS = "api_access"


class AuditLog(Base):
    """Audit logs for tracking user actions"""
    __tablename__ = "audit_logs"

    id = Column(UUID, primary_key=True, index=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey("users.id"), nullable=True)  # Nullable for system actions
    org_id = Column(UUID, ForeignKey("organizations.id"), nullable=False)
    action = Column(SQLEnum(AuditActionType), nullable=False)
    resource_type = Column(String, nullable=False)  # User, Workflow, Task, etc.
    resource_id = Column(UUID, nullable=True)  # ID of the affected resource
    description = Column(Text, nullable=True)  # Human-readable description
    
    # Store additional context as JSON
    context = Column(JSON, nullable=True)
    
    # Client information
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    
    # Timestamps
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", backref="audit_logs")
    organization = relationship("Organization", backref="audit_logs")
    
    def __repr__(self):
        return f"<AuditLog {self.action} on {self.resource_type}>"