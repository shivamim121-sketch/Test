"""CheckIn model - daily patient check-in responses."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base


class CheckIn(Base):
    __tablename__ = "checkins"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), index=True, nullable=False)
    day_number = Column(Integer, nullable=False)  # 1-14
    
    status = Column(String, default="PENDING")  # PENDING, SENT, COMPLETED, MISSED
    sent_at = Column(DateTime, nullable=True)
    replied_at = Column(DateTime, nullable=True)
    
    # Patient responses (JSON for flexibility)
    responses = Column(JSON, default=dict)
    pain_level = Column(Integer, nullable=True)  # 0-4 scale
    
    # AI risk analysis
    risk_score = Column(Integer, default=0)
    risk_level = Column(String, default="LOW")  # LOW, MEDIUM, HIGH, CRITICAL
    risk_reasons = Column(JSON, default=list)
    
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    patient = relationship("Patient", back_populates="checkins")
