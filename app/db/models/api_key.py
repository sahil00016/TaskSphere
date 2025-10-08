import uuid
from datetime import datetime

from sqlalchemy import Column, String, UUID, ForeignKey, DateTime, Boolean, Text
from sqlalchemy.orm import relationship

from app.db.session import Base


class ApiKey(Base):
    """API Keys for programmatic access to the API"""
    __tablename__ = "api_keys"

    id = Column(UUID, primary_key=True, index=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey("users.id"), nullable=False)
    org_id = Column(UUID, ForeignKey("organizations.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    
    # The key should be stored hashed, similar to password
    key_hash = Column(String, nullable=False)
    
    # Key metadata
    last_used_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Permissions (could be expanded to more granular permissions)
    read_only = Column(Boolean, default=False)
    
    # Relationships
    user = relationship("User", backref="api_keys")
    organization = relationship("Organization", backref="api_keys")
    
    def __repr__(self):
        return f"<ApiKey {self.name}>"
    
    @property
    def is_expired(self):
        """Check if the API key is expired"""
        if not self.expires_at:
            return False
        return datetime.utcnow() > self.expires_at
    
    @property
    def is_valid(self):
        """Check if the API key is valid"""
        return self.is_active and not self.is_expired