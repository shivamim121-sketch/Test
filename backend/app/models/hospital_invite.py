"""HospitalInvite model - invite links for hospital staff onboarding."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base


class HospitalInvite(Base):
    __tablename__ = "hospital_invites"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    hospital_id = Column(UUID(as_uuid=True), ForeignKey("hospitals.id"), nullable=False, index=True)
    
    email = Column(String, nullable=False, index=True)
    role = Column(String, default="COORDINATOR")  # HOSPITAL_ADMIN, COORDINATOR, DOCTOR
    
    # Invite token (secure random)
    token = Column(String, unique=True, nullable=False, index=True)
    
    # Lifecycle
    expires_at = Column(DateTime, nullable=False)
    used_at = Column(DateTime, nullable=True)
    is_used = Column(Boolean, default=False)
    
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
