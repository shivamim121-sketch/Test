"""
Ojas HealthTech - Seed Data
Initial data for development and demo environments.
"""

import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import get_password_hash
from app.core.encryption import encrypt_field
from app.models.hospital import Hospital
from app.models.user import User
from app.models.patient import Patient
from app.models.checkin import CheckIn
from app.models.timeline import TimelineEvent


async def seed(db: AsyncSession):
    """Seed initial data for development."""
    
    # Create hospital
    hospital = Hospital(
        id=uuid.UUID("12345678-1234-1234-1234-123456789abc"),
        name="Apollo Hospitals",
        city="Chennai",
        state="Tamil Nadu",
        bed_count=200,
        nabh_level="Full",
        contact_email=encrypt_field("admin@apollo.com"),
        contact_phone=encrypt_field("+91-44-2829-0200"),
        plan_type="trial",
        is_active=True,
    )
    db.add(hospital)
    
    # Create super admin
    super_admin = User(
        id=uuid.UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"),
        email="admin@ojas.care",
        hashed_password=get_password_hash("Admin@123"),
        full_name="System Administrator",
        role="SUPER_ADMIN",
        is_active=True,
    )
    db.add(super_admin)
    
    # Create hospital admin
    hospital_admin = User(
        id=uuid.UUID("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"),
        email="dr.sharma@apollo.com",
        hashed_password=get_password_hash("Doctor@123"),
        full_name="Dr. Rajesh Sharma",
        role="HOSPITAL_ADMIN",
        hospital_id=hospital.id,
        is_active=True,
    )
    db.add(hospital_admin)
    
    # Create coordinator
    coordinator = User(
        id=uuid.UUID("cccccccc-cccc-cccc-cccc-cccccccccccc"),
        email="nurse.priya@apollo.com",
        hashed_password=get_password_hash("Nurse@123"),
        full_name="Nurse Priya Kumar",
        role="COORDINATOR",
        hospital_id=hospital.id,
        is_active=True,
    )
    db.add(coordinator)
    
    # Create demo patients
    demo_patients = [
        {
            "name": "Ramesh Patel",
            "age": 65,
            "surgery": "Knee Replacement",
            "doctor": "Dr. Rajesh Sharma",
            "specialty": "Orthopedics",
        },
        {
            "name": "Sunita Devi",
            "age": 58,
            "surgery": "CABG",
            "doctor": "Dr. Rajesh Sharma",
            "specialty": "Cardiothoracic Surgery",
        },
        {
            "name": "Mohammed Ali",
            "age": 45,
            "surgery": "Appendectomy",
            "doctor": "Dr. Rajesh Sharma",
            "specialty": "General Surgery",
        },
    ]
    
    for i, demo in enumerate(demo_patients):
        patient = Patient(
            hospital_id=hospital.id,
            full_name=encrypt_field(demo["name"]),
            mobile=encrypt_field(f"+91-98765-{43210 + i}"),
            family_mobile=encrypt_field(f"+91-98765-{54321 + i}"),
            age=demo["age"],
            surgery_type=demo["surgery"],
            discharge_date=datetime.now(timezone.utc) - timedelta(days=i + 1),
            doctor_name=encrypt_field(demo["doctor"]),
            doctor_specialty=demo["specialty"],
            bed_number=encrypt_field(f"ICU-{101 + i}"),
            uhid=encrypt_field(f"UHID-{2026}-{1000 + i}"),
            instructions="Keep wound dry. Take prescribed medicines. Walk daily.",
            status="ACTIVE",
            current_day=i + 1,
            total_days=14,
            response_rate=0.0,
        )
        db.add(patient)
        await db.flush()
        
        # Create check-ins
        for day in range(1, 15):
            db.add(CheckIn(
                patient_id=patient.id,
                day_number=day,
                status="COMPLETED" if day <= i + 1 else "PENDING",
            ))
        
        # Timeline event
        db.add(TimelineEvent(
            patient_id=patient.id,
            event_type="ENROLLMENT",
            title="Patient Enrolled",
            description=f"{demo['name']} enrolled for {demo['surgery']} post-discharge monitoring.",
            day_number=0,
        ))
    
    await db.commit()
    print("Seed data loaded successfully!")
    print("Default accounts:")
    print("  Super Admin: admin@ojas.care / Admin@123")
    print("  Hospital Admin: dr.sharma@apollo.com / Doctor@123")
    print("  Coordinator: nurse.priya@apollo.com / Nurse@123")
