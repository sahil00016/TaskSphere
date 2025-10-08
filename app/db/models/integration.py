import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import Column, String, UUID, ForeignKey, DateTime, Boolean, JSON, Enum as SQLEnum, Text
from sqlalchemy.orm import relationship

from app.db.session import Base


class IntegrationType(str, Enum):
    """Types of integrations supported by the system"""
    GITHUB = "github"
    SLACK = "slack" 
    GOOGLE_SHEETS = "google_sheets"
    JIRA = "jira"
    TRELLO = "trello"
    ASANA = "asana"
    CUSTOM_API = "custom_api"


class IntegrationStatus(str, Enum):
    """Status of integration connection"""
    ACTIVE = "active"
    EXPIRED = "expired"
    REVOKED = "revoked"
    FAILED = "failed"
    PENDING = "pending"


class Integration(Base):
    """Integration model for storing external service credentials and configuration"""
    __tablename__ = "integrations"

    id = Column(UUID, primary_key=True, index=True, default=uuid.uuid4)
    org_id = Column(UUID, ForeignKey("organizations.id"), nullable=False, index=True)
    user_id = Column(UUID, ForeignKey("users.id"), nullable=False)  # User who created the integration
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    type = Column(SQLEnum(IntegrationType), nullable=False)
    status = Column(SQLEnum(IntegrationStatus), default=IntegrationStatus.PENDING)
    
    # Credentials and config stored as encrypted JSON
    config = Column(JSON, nullable=False)
    credentials = Column(JSON, nullable=False)
    
    # Token management
    access_token = Column(String, nullable=True)
    refresh_token = Column(String, nullable=True)
    token_expires_at = Column(DateTime, nullable=True)
    
    # Metadata
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_used_at = Column(DateTime, nullable=True)
    
    # Relationships
    organization = relationship("Organization", back_populates="integrations")
    user = relationship("User", back_populates="integrations")
    
    def __repr__(self):
        return f"<Integration {self.name} ({self.type})>"
    
    @property
    def is_expired(self):
        """Check if the integration token is expired"""
        if not self.token_expires_at:
            return False
        return datetime.utcnow() > self.token_expires_at