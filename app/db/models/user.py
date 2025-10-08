import uuid
from datetime import datetime

from sqlalchemy import Column, String, UUID, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship

from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID, primary_key=True, index=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    org_id = Column(UUID, ForeignKey("organizations.id"))
    is_admin = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    organization = relationship("Organization", back_populates="users")
    workflows = relationship("Workflow", back_populates="user")
    integrations = relationship("Integration", back_populates="user")

    def __repr__(self):
        return f"<User {self.email}>"