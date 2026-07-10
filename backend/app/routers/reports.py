"""Reports Router - NABH compliant PDF report generation."""

import uuid
import logging
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

from app.core.database import get_db
from app.core.rbac import Permission, require_permission, get_current_user, CurrentUser
from app.core.encryption import decrypt_field
from app.models.patient import Patient
from app.models.checkin import CheckIn
from app.models.escalation import Escalation
from app.services.pdf_generator import generate_nabh_report

router = APIRouter(prefix="/reports", tags=["Reports"])
logger = logging.getLogger(__name__)


class ReportFilter(BaseModel):
    patient_id: str | None = None
    start_date: str | None = None
    end_date: str | None = None


@router.get("/patient/{patient_id}/pdf")
async def generate_patient_report(
    patient_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_permission(Permission.REPORT_GENERATE)),
):
    """Generate NABH compliant PDF report for a patient."""
    hospital_id = current_user.require_hospital()
    
    query = select(Patient).options(
        selectinload(Patient.checkins),
        selectinload(Patient.escalations),
        selectinload(Patient.timeline),
    ).where(Patient.id == uuid.UUID(patient_id))
    
    if hospital_id:
        query = query.where(Patient.hospital_id == uuid.UUID(hospital_id))
    
    result = await db.execute(query)
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Patient not found")
    
    # Decrypt patient data for report
    patient_data = {
        "id": str(p.id),
        "full_name": decrypt_field(p.full_name),
        "age": p.age,
        "surgery_type": p.surgery_type,
        "discharge_date": p.discharge_date,
        "doctor_name": decrypt_field(p.doctor_name),
        "doctor_specialty": p.doctor_specialty,
        "uhid": decrypt_field(p.uhid),
        "status": p.status,
        "response_rate": p.response_rate,
        "risk_level": p.risk_level,
        "readmission_risk": p.readmission_risk,
        "checkins": [
            {
                "day": c.day_number,
                "status": c.status,
                "risk_level": c.risk_level,
                "responses": c.responses,
            }
            for c in sorted(p.checkins, key=lambda x: x.day_number)
        ],
        "escalations": [
            {
                "level": e.level,
                "status": e.status,
                "trigger_type": e.trigger_type,
                "created_at": e.created_at,
            }
            for e in p.escalations
        ],
    }
    
    # Generate PDF
    pdf_buffer = generate_nabh_report(patient_data, generated_by=current_user.email)
    
    filename = f"NABH_Report_{patient_data['full_name'].replace(' ', '_')}_{datetime.now(timezone.utc).strftime('%Y%m%d')}.pdf"
    
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/dashboard-summary")
async def get_dashboard_summary(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: CurrentUser = Depends(require_permission(Permission.REPORT_GENERATE)),
):
    """Get dashboard summary statistics."""
    hospital_id = current_user.require_hospital()
    
    query = select(Patient)
    if hospital_id:
        query = query.where(Patient.hospital_id == uuid.UUID(hospital_id))
    
    # Counts by status
    total = await db.execute(select(func.count()).select_from(query.subquery()))
    active = await db.execute(
        select(func.count()).select_from(query.subquery()).where(Patient.status == "ACTIVE")
    )
    escalated = await db.execute(
        select(func.count()).select_from(query.subquery()).where(Patient.status == "ESCALATED")
    )
    completed = await db.execute(
        select(func.count()).select_from(query.subquery()).where(Patient.status == "COMPLETED")
    )
    
    # Risk distribution
    low_risk = await db.execute(
        select(func.count()).select_from(query.subquery()).where(Patient.risk_level == "LOW")
    )
    medium_risk = await db.execute(
        select(func.count()).select_from(query.subquery()).where(Patient.risk_level == "MEDIUM")
    )
    high_risk = await db.execute(
        select(func.count()).select_from(query.subquery()).where(Patient.risk_level == "HIGH")
    )
    critical_risk = await db.execute(
        select(func.count()).select_from(query.subquery()).where(Patient.risk_level == "CRITICAL")
    )
    
    # Average response rate
    avg_response = await db.execute(
        select(func.avg(Patient.response_rate)).where(Patient.hospital_id == uuid.UUID(hospital_id)) if hospital_id
        else select(func.avg(Patient.response_rate))
    )
    
    return {
        "patients": {
            "total": total.scalar() or 0,
            "active": active.scalar() or 0,
            "escalated": escalated.scalar() or 0,
            "completed": completed.scalar() or 0,
        },
        "risk_distribution": {
            "low": low_risk.scalar() or 0,
            "medium": medium_risk.scalar() or 0,
            "high": high_risk.scalar() or 0,
            "critical": critical_risk.scalar() or 0,
        },
        "avg_response_rate": round(avg_response.scalar() or 0, 1),
    }
