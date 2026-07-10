"""Escalations Router - Triage workflow with AI coach suggestions."""

import uuid
import logging
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.core.encryption import decrypt_field
from app.core.rbac import Permission, require_permission, get_current_user, CurrentUser
from app.core.audit import log_audit, get_client_info
from app.models.escalation import Escalation
from app.models.patient import Patient
from app.models.timeline import TimelineEvent
from app.services.coach_suggestions import get_suggestions

router = APIRouter(prefix="/escalations", tags=["Escalations"])
logger = logging.getLogger(__name__)


class ResolveRequest(BaseModel):
    resolution_note: str = Field(..., min_length=1, max_length=1000)
    assign_to: str | None = None


class AssignRequest(BaseModel):
    assigned_to: str = Field(..., min_length=1)
    note: str | None = None


@router.get("")
async def list_escalations(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_permission(Permission.PATIENT_READ)),
    status_filter: str = "OPEN",
    page: int = 1,
    limit: int = 50,
):
    """List escalations with filtering and AI suggestions."""
    hospital_id = current_user.require_hospital()
    
    query = select(Escalation).options(
        selectinload(Escalation.patient)
    ).join(Patient)
    
    if hospital_id:
        query = query.where(Patient.hospital_id == uuid.UUID(hospital_id))
    if status_filter:
        query = query.where(Escalation.status == status_filter.upper())
    
    # Get total
    from sqlalchemy import func
    count_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = count_result.scalar() or 0
    
    query = query.order_by(Escalation.created_at.desc()).offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    escalations = result.scalars().all()
    
    data = []
    for e in escalations:
        p = e.patient
        data.append({
            "id": str(e.id),
            "patient_id": str(e.patient_id),
            "patient_name": decrypt_field(p.full_name) if p else "Unknown",
            "age": p.age if p else None,
            "surgery_type": p.surgery_type if p else None,
            "level": e.level,
            "status": e.status,
            "trigger_type": e.trigger_type,
            "trigger_detail": e.trigger_detail,
            "description": e.description,
            "created_at": e.created_at.isoformat() if e.created_at else None,
            "resolved_at": e.resolved_at.isoformat() if e.resolved_at else None,
            "resolution_note": e.resolution_note,
            "suggestions": get_suggestions(e.trigger_type, decrypt_field(p.doctor_name) if p else "Doctor"),
        })
    
    return {"data": data, "total": total, "page": page, "limit": limit}


@router.get("/{escalation_id}")
async def get_escalation(
    escalation_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_permission(Permission.PATIENT_READ)),
):
    """Get single escalation detail."""
    hospital_id = current_user.require_hospital()
    
    query = select(Escalation).options(selectinload(Escalation.patient)).join(Patient)
    query = query.where(Escalation.id == uuid.UUID(escalation_id))
    if hospital_id:
        query = query.where(Patient.hospital_id == uuid.UUID(hospital_id))
    
    result = await db.execute(query)
    e = result.scalar_one_or_none()
    if not e:
        raise HTTPException(404, "Escalation not found")
    
    p = e.patient
    return {
        "id": str(e.id),
        "patient_id": str(e.patient_id),
        "patient_name": decrypt_field(p.full_name) if p else "Unknown",
        "patient_age": p.age if p else None,
        "patient_surgery": p.surgery_type if p else None,
        "level": e.level,
        "status": e.status,
        "trigger_type": e.trigger_type,
        "trigger_detail": e.trigger_detail,
        "description": e.description,
        "created_at": e.created_at.isoformat() if e.created_at else None,
        "resolved_at": e.resolved_at.isoformat() if e.resolved_at else None,
        "resolution_note": e.resolution_note,
        "suggestions": get_suggestions(e.trigger_type, decrypt_field(p.doctor_name) if p else "Doctor"),
    }


@router.post("/{escalation_id}/resolve")
async def resolve_escalation(
    escalation_id: str,
    req: ResolveRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_permission(Permission.ESCALATION_RESOLVE)),
):
    """Resolve an escalation with a note."""
    hospital_id = current_user.require_hospital()
    
    result = await db.execute(
        select(Escalation).where(Escalation.id == uuid.UUID(escalation_id))
    )
    e = result.scalar_one_or_none()
    if not e:
        raise HTTPException(404, "Escalation not found")
    
    # Verify patient belongs to hospital
    p_result = await db.execute(
        select(Patient).where(Patient.id == e.patient_id)
    )
    p = p_result.scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Patient not found")
    
    if hospital_id and str(p.hospital_id) != hospital_id:
        raise HTTPException(403, "Not authorized to resolve this escalation")
    
    # Resolve
    e.status = "RESOLVED"
    e.resolution_note = req.resolution_note
    e.resolved_at = datetime.now(timezone.utc)
    e.resolved_by = uuid.UUID(current_user.user_id)
    
    # Check if all escalations resolved - restore patient status
    open_count_result = await db.execute(
        select(Escalation).where(
            Escalation.patient_id == e.patient_id,
            Escalation.status == "OPEN",
        )
    )
    open_escalations = open_count_result.scalars().all()
    if len(open_escalations) == 0:
        p.status = "ACTIVE"
    
    # Timeline event
    db.add(TimelineEvent(
        patient_id=e.patient_id,
        event_type="HUMAN_ACTION",
        title="Escalation Resolved",
        description=req.resolution_note,
        day_number=p.current_day,
    ))
    
    await db.commit()
    
    # Audit
    ip, ua = get_client_info(request)
    await log_audit(db, current_user.user_id, hospital_id,
                    "RESOLVE", "escalations", str(e.id), ip, ua, True)
    await db.commit()
    
    return {"message": "Escalation resolved", "patient_status": p.status}


@router.post("/{escalation_id}/assign")
async def assign_escalation(
    escalation_id: str,
    req: AssignRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_permission(Permission.ESCALATION_RESOLVE)),
):
    """Assign an escalation to a staff member."""
    hospital_id = current_user.require_hospital()
    
    result = await db.execute(
        select(Escalation).where(Escalation.id == uuid.UUID(escalation_id))
    )
    e = result.scalar_one_or_none()
    if not e:
        raise HTTPException(404, "Escalation not found")
    
    e.assigned_to = uuid.UUID(req.assigned_to)
    e.status = "ASSIGNED"
    
    await db.commit()
    
    ip, ua = get_client_info(request)
    await log_audit(db, current_user.user_id, hospital_id,
                    "ASSIGN", "escalations", str(e.id), ip, ua, True)
    await db.commit()
    
    return {"message": "Escalation assigned"}


@router.get("/stats/summary")
async def get_escalation_stats(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_permission(Permission.PATIENT_READ)),
):
    """Get escalation statistics for dashboard."""
    hospital_id = current_user.require_hospital()
    
    from sqlalchemy import func
    
    query = select(Escalation).join(Patient)
    if hospital_id:
        query = query.where(Patient.hospital_id == uuid.UUID(hospital_id))
    
    # Count by status
    open_count = await db.execute(
        select(func.count()).select_from(query.subquery()).where(Escalation.status == "OPEN")
    )
    resolved_count = await db.execute(
        select(func.count()).select_from(query.subquery()).where(Escalation.status == "RESOLVED")
    )
    critical_count = await db.execute(
        select(func.count()).select_from(query.subquery()).where(Escalation.level == "CRITICAL")
    )
    
    return {
        "open": open_count.scalar() or 0,
        "resolved": resolved_count.scalar() or 0,
        "critical": critical_count.scalar() or 0,
    }
