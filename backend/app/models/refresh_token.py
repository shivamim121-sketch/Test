"""RefreshToken model - secure token rotation for JWT auth."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    # Token stored as hash (never store raw tokens)
    token_hash = Column(String, nullable=False)
    
    # Token lifecycle
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    revoked_at = Column(DateTime, nullable=True)
    is_revoked = Column(Boolean, default=False)
    
    # Device info for security monitoring
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
