"""SuperAdmin Router - System administration endpoints."""

import uuid
import secrets
import os
import logging
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, text
from pydantic import BaseModel, EmailStr, Field

from app.core.database import get_db, engine, Base
from app.core.rbac import require_superadmin, get_current_user, CurrentUser
from app.core.encryption import encrypt_field
from app.models.hospital import Hospital
from app.models.user import User
from app.models.hospital_invite import HospitalInvite
from app.models.patient import Patient
from app.models.audit_log import AuditLog

router = APIRouter(prefix="/superadmin", tags=["SuperAdmin"])
logger = logging.getLogger(__name__)


class HospitalCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    city: str = Field(..., min_length=1)
    state: str = Field(..., min_length=1)
    bed_count: int = Field(100, ge=1)
    nabh_level: str = "Entry Level"
    contact_email: EmailStr
    contact_phone: str = Field(..., min_length=5)


class InviteCreate(BaseModel):
    email: EmailStr
    role: str = "HOSPITAL_ADMIN"


@router.post("/hospitals")
async def create_hospital(
    req: HospitalCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_superadmin),
):
    """Create a new hospital (SuperAdmin only)."""
    hospital = Hospital(
        name=req.name.strip(),
        city=req.city.strip(),
        state=req.state.strip(),
        bed_count=req.bed_count,
        nabh_level=req.nabh_level,
        contact_email=encrypt_field(req.contact_email),
        contact_phone=encrypt_field(req.contact_phone),
    )
    db.add(hospital)
    await db.commit()
    await db.refresh(hospital)
    
    logger.info(f"Hospital created: {hospital.name} by {current_user.email}")
    return {"id": str(hospital.id), "name": hospital.name, "message": "Hospital created"}


@router.get("/hospitals")
async def list_hospitals(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_superadmin),
):
    """List all hospitals with patient counts."""
    result = await db.execute(select(Hospital).where(Hospital.is_active == True))
    hospitals = result.scalars().all()
    
    data = []
    for h in hospitals:
        patient_count = await db.execute(
            select(func.count()).select_from(Patient).where(Patient.hospital_id == h.id)
        )
        user_count = await db.execute(
            select(func.count()).select_from(User).where(User.hospital_id == h.id)
        )
        data.append({
            "id": str(h.id),
            "name": h.name,
            "city": h.city,
            "state": h.state,
            "bed_count": h.bed_count,
            "nabh_level": h.nabh_level,
            "plan_type": h.plan_type,
            "patient_count": patient_count.scalar(),
            "user_count": user_count.scalar(),
            "created_at": h.created_at.isoformat() if h.created_at else None,
        })
    return data


@router.get("/hospitals/{hospital_id}")
async def get_hospital(
    hospital_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_superadmin),
):
    """Get detailed hospital info."""
    result = await db.execute(select(Hospital).where(Hospital.id == uuid.UUID(hospital_id)))
    h = result.scalar_one_or_none()
    if not h:
        raise HTTPException(404, "Hospital not found")
    
    patient_count = await db.execute(
        select(func.count()).select_from(Patient).where(Patient.hospital_id == h.id)
    )
    user_count = await db.execute(
        select(func.count()).select_from(User).where(User.hospital_id == h.id)
    )
    
    return {
        "id": str(h.id),
        "name": h.name,
        "city": h.city,
        "state": h.state,
        "bed_count": h.bed_count,
        "nabh_level": h.nabh_level,
        "patient_count": patient_count.scalar(),
        "user_count": user_count.scalar(),
        "settings": h.settings or {},
        "created_at": h.created_at.isoformat() if h.created_at else None,
    }


@router.post("/hospitals/{hospital_id}/invite")
async def invite_user(
    hospital_id: str,
    req: InviteCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_superadmin),
):
    """Create an invite link for hospital staff."""
    h_result = await db.execute(select(Hospital).where(Hospital.id == uuid.UUID(hospital_id)))
    if not h_result.scalar_one_or_none():
        raise HTTPException(404, "Hospital not found")
    
    token = secrets.token_urlsafe(32)
    invite = HospitalInvite(
        hospital_id=uuid.UUID(hospital_id),
        email=req.email,
        role=req.role,
        token=token,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=48),
        created_by=uuid.UUID(current_user.user_id),
    )
    db.add(invite)
    await db.commit()
    
    frontend_url = os.getenv("FRONTEND_URL", "https://app.ojas.care")
    invite_link = f"{frontend_url}/accept-invite?token={token}"
    
    return {
        "message": "Invite created",
        "token": token,
        "link": invite_link,
        "expires_at": invite.expires_at.isoformat(),
    }


@router.get("/audit-logs")
async def get_audit_logs(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_superadmin),
    limit: int = 100,
    offset: int = 0,
):
    """Get system audit logs."""
    result = await db.execute(
        select(AuditLog).order_by(AuditLog.timestamp.desc()).limit(limit).offset(offset)
    )
    logs = result.scalars().all()
    return {
        "logs": [{
            "id": str(l.id),
            "user_id": str(l.user_id) if l.user_id else None,
            "hospital_id": str(l.hospital_id) if l.hospital_id else None,
            "action": l.action,
            "resource": l.resource,
            "resource_id": l.resource_id,
            "ip_address": l.ip_address,
            "timestamp": l.timestamp.isoformat() if l.timestamp else None,
            "success": l.success,
            "details": l.details,
        } for l in logs],
        "limit": limit,
        "offset": offset,
    }


@router.get("/stats/overview")
async def get_system_overview(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_superadmin),
):
    """Get system-wide statistics."""
    hospital_count = await db.execute(select(func.count()).select_from(Hospital))
    patient_count = await db.execute(select(func.count()).select_from(Patient))
    user_count = await db.execute(select(func.count()).select_from(User))
    
    # Active patients
    active_patients = await db.execute(
        select(func.count()).select_from(Patient).where(Patient.status == "ACTIVE")
    )
    escalated_patients = await db.execute(
        select(func.count()).select_from(Patient).where(Patient.status == "ESCALATED")
    )
    
    return {
        "hospitals": hospital_count.scalar(),
        "patients": patient_count.scalar(),
        "users": user_count.scalar(),
        "active_patients": active_patients.scalar(),
        "escalated_patients": escalated_patients.scalar(),
    }


@router.post("/reset-database")
async def reset_database(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_superadmin),
):
    """Reset database (emergency use only)."""
    reset_key = os.getenv("RESET_KEY")
    if not reset_key:
        raise HTTPException(500, "RESET_KEY not configured")
    
    if request.headers.get("X-Reset-Key") != reset_key:
        raise HTTPException(403, "Invalid reset key")
    
    tables = [
        "refresh_tokens", "audit_logs", "timeline_events",
        "escalations", "checkins", "patients",
        "users", "hospital_invites", "hospitals",
    ]
    
    for table in tables:
        try:
            await db.execute(text(f"DROP TABLE IF EXISTS {table} CASCADE"))
        except Exception:
            pass
    
    await db.commit()
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    try:
        from seed_data import seed
        await seed(db)
    except ImportError:
        pass
    
    logger.warning(f"Database reset by {current_user.email}")
    return {"message": "Database reset and seeded successfully"}
