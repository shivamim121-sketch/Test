"""WhatsApp Router - Send and track WhatsApp messages."""

import uuid
import logging
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.encryption import decrypt_field
from app.core.rbac import Permission, require_permission, get_current_user, CurrentUser
from app.models.patient import Patient
from app.models.whatsapp_log import WhatsAppMessageLog
from app.services.whatsapp import send_whatsapp_message

router = APIRouter(prefix="/whatsapp", tags=["WhatsApp"])
logger = logging.getLogger(__name__)


@router.post("/send-checkin/{patient_id}/{day}")
async def send_checkin(
    patient_id: str,
    day: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_permission(Permission.PATIENT_UPDATE)),
):
    """Send a check-in message via WhatsApp."""
    hospital_id = current_user.require_hospital()
    
    query = select(Patient).where(Patient.id == uuid.UUID(patient_id))
    if hospital_id:
        query = query.where(Patient.hospital_id == uuid.UUID(hospital_id))
    
    result = await db.execute(query)
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Patient not found")
    
    mobile = decrypt_field(p.mobile)
    name = decrypt_field(p.full_name)
    
    message = (
        f"Day {day} Check-in: Hi {name}, how are you feeling today? "
        "Please reply with your pain level (0=None, 1=Mild, 2=Moderate, 3=Severe, 4=Extreme) "
        "and let us know if you have fever, swelling, or bleeding."
    )
    
    # Log attempt
    log = WhatsAppMessageLog(
        patient_id=p.id,
        message_type=f"day_{day}_checkin",
        direction="OUTBOUND",
        status="SENT",
        message_content=message,
    )
    db.add(log)
    await db.commit()
    
    try:
        resp = await send_whatsapp_message(mobile, message)
        return {"message": "Check-in sent", "whatsapp_response": resp}
    except Exception as e:
        log.status = "FAILED"
        log.error_message = str(e)
        log.retry_count += 1
        await db.commit()
        logger.error(f"WhatsApp send failed: {e}")
        return {"message": "Check-in queued for retry", "error": str(e)}


@router.get("/status/{patient_id}")
async def get_whatsapp_status(
    patient_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_permission(Permission.PATIENT_READ)),
):
    """Get WhatsApp message history for a patient."""
    hospital_id = current_user.require_hospital()
    
    if hospital_id:
        patient_check = await db.execute(
            select(Patient).where(
                Patient.id == uuid.UUID(patient_id),
                Patient.hospital_id == uuid.UUID(hospital_id),
            )
        )
        if not patient_check.scalar_one_or_none():
            raise HTTPException(403, "Not authorized to view this patient")
    
    result = await db.execute(
        select(WhatsAppMessageLog)
        .where(WhatsAppMessageLog.patient_id == uuid.UUID(patient_id))
        .order_by(WhatsAppMessageLog.sent_at.desc())
    )
    logs = result.scalars().all()
    
    return {
        "messages": [{
            "id": str(l.id),
            "message_type": l.message_type,
            "direction": l.direction,
            "status": l.status,
            "sent_at": l.sent_at.isoformat() if l.sent_at else None,
            "delivered_at": l.delivered_at.isoformat() if l.delivered_at else None,
            "read_at": l.read_at.isoformat() if l.read_at else None,
            "retry_count": l.retry_count,
        } for l in logs],
    }


@router.post("/send-custom/{patient_id}")
async def send_custom_message(
    patient_id: str,
    message: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_permission(Permission.PATIENT_UPDATE)),
):
    """Send a custom WhatsApp message to a patient."""
    hospital_id = current_user.require_hospital()
    
    query = select(Patient).where(Patient.id == uuid.UUID(patient_id))
    if hospital_id:
        query = query.where(Patient.hospital_id == uuid.UUID(hospital_id))
    
    result = await db.execute(query)
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Patient not found")
    
    mobile = decrypt_field(p.mobile)
    
    log = WhatsAppMessageLog(
        patient_id=p.id,
        message_type="custom",
        direction="OUTBOUND",
        status="SENT",
        message_content=message,
    )
    db.add(log)
    await db.commit()
    
    try:
        resp = await send_whatsapp_message(mobile, message)
        return {"message": "Message sent", "whatsapp_response": resp}
    except Exception as e:
        log.status = "FAILED"
        log.error_message = str(e)
        await db.commit()
        return {"message": "Failed to send", "error": str(e)}
