"""WhatsAppMessageLog model - track all WhatsApp communications."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base


class WhatsAppMessageLog(Base):
    __tablename__ = "whatsapp_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False, index=True)
    
    message_type = Column(String, nullable=False)  # day_1_checkin, welcome, alert, followup
    direction = Column(String, default="OUTBOUND")  # OUTBOUND, INBOUND
    status = Column(String, default="SENT")  # SENT, DELIVERED, READ, FAILED
    
    # Content (may be encrypted for sensitive messages)
    message_content = Column(String, nullable=True)
    
    # Timestamps
    sent_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    delivered_at = Column(DateTime, nullable=True)
    read_at = Column(DateTime, nullable=True)
    
    # Error tracking
    error_message = Column(String, nullable=True)
    retry_count = Column(Integer, default=0)
