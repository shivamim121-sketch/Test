"""Hospital model - multi-tenant isolation unit."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, DateTime, JSON, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base


class Hospital(Base):
    __tablename__ = "hospitals"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, index=True, nullable=False)
    city = Column(String, nullable=False)
    state = Column(String, nullable=False)
    bed_count = Column(Integer, default=100)
    nabh_level = Column(String, default="Entry Level")
    contact_email = Column(String, nullable=True)
    contact_phone = Column(String, nullable=True)
    plan_type = Column(String, default="trial")
    logo_url = Column(String, nullable=True)
    nabh_certificate_number = Column(String, nullable=True)
    settings = Column(JSON, default=dict)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    users = relationship("User", back_populates="hospital")
    patients = relationship("Patient", back_populates="hospital")
