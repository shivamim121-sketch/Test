"""Patient model - encrypted PII for post-discharge monitoring."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Float, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base


class Patient(Base):
    __tablename__ = "patients"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    hospital_id = Column(UUID(as_uuid=True), ForeignKey("hospitals.id"), index=True, nullable=False)
    
    # Encrypted PII fields
    full_name = Column(String, nullable=False)
    mobile = Column(String, nullable=False)
    family_mobile = Column(String, nullable=False)
    uhid = Column(String, nullable=False)  # Unique Hospital ID
    bed_number = Column(String, nullable=True)
    doctor_name = Column(String, nullable=False)
    doctor_specialty = Column(String, nullable=False)
    
    # Non-sensitive fields
    age = Column(Integer, nullable=False)
    surgery_type = Column(String, nullable=False)
    discharge_date = Column(DateTime, nullable=False)
    instructions = Column(Text, nullable=True)
    
    # Monitoring state
    status = Column(String, default="ACTIVE", index=True)  # ACTIVE, ESCALATED, COMPLETED, DROPPED
    current_day = Column(Integer, default=1)
    total_days = Column(Integer, default=14)
    response_rate = Column(Float, default=0.0)
    
    # AI-derived risk scores
    risk_score = Column(Integer, default=0)
    risk_level = Column(String, default="LOW")  # LOW, MEDIUM, HIGH, CRITICAL
    readmission_risk = Column(String, default="LOW")  # LOW, MEDIUM, HIGH
    
    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    hospital = relationship("Hospital", back_populates="patients")
    checkins = relationship("CheckIn", back_populates="patient", cascade="all, delete-orphan", lazy="selectin")
    escalations = relationship("Escalation", back_populates="patient", cascade="all, delete-orphan", lazy="selectin")
    timeline = relationship("TimelineEvent", back_populates="patient", cascade="all, delete-orphan", lazy="selectin")
