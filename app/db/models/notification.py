import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import Column, String, UUID, ForeignKey, DateTime, Boolean, Enum as SQLEnum, Text, JSON
from sqlalchemy.orm import relationship

from app.db.session import Base


class NotificationType(str, Enum):
    """Types of notifications"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    SUCCESS = "success"


class NotificationChannel(str, Enum):
    """Channels through which notifications can be delivered"""
    IN_APP = "in_app"
    EMAIL = "email"
    SLACK = "slack"
    SMS = "sms"
    WEBHOOK = "webhook"


class Notification(Base):
    """Notifications for users"""
    __tablename__ = "notifications"

    id = Column(UUID, primary_key=True, index=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey("users.id"), nullable=False)
    org_id = Column(UUID, ForeignKey("organizations.id"), nullable=False)
    
    # Content
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    notification_type = Column(SQLEnum(NotificationType), nullable=False, default=NotificationType.INFO)
    
    # Delivery information
    channel = Column(SQLEnum(NotificationChannel), nullable=False, default=NotificationChannel.IN_APP)
    is_read = Column(Boolean, default=False)  # For in-app notifications
    delivered_at = Column(DateTime, nullable=True)  # When the notification was delivered
    
    # Optional link to a resource
    resource_type = Column(String, nullable=True)  # Workflow, Task, etc.
    resource_id = Column(UUID, nullable=True)
    
    # For email/SMS/webhook notifications
    recipient = Column(String, nullable=True)  # Email address, phone number, webhook URL
    delivery_status = Column(String, nullable=True)  # success, failed, pending
    delivery_data = Column(JSON, nullable=True)  # Additional data about delivery
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    read_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", backref="notifications")
    organization = relationship("Organization", backref="notifications")
    
    def __repr__(self):
        return f"<Notification {self.title} ({self.notification_type})>"