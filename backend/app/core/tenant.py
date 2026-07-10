"""
Ojas HealthTech - Multi-Tenant Isolation
Ensures hospital-level data isolation with automatic tenant scoping.
"""

from fastapi import HTTPException, Request
from app.core.rbac import CurrentUser


def require_tenant(request: Request) -> str | None:
    """
    Extract tenant (hospital) ID from the request.
    Superadmins can access without a specific tenant.
    """
    user: CurrentUser = getattr(request.state, "user", None)
    if user:
        return user.require_hospital()
    
    # Fallback to request state if user not in state
    hospital_id = getattr(request.state, "hospital_id", None)
    role = getattr(request.state, "role", None)
    
    if role == "SUPER_ADMIN":
        return hospital_id
    
    if not hospital_id:
        raise HTTPException(403, "Hospital context required")
    
    return hospital_id


def check_tenant_access(current_user: CurrentUser, target_hospital_id: str) -> bool:
    """Check if a user can access data for a specific hospital."""
    if current_user.is_superadmin():
        return True
    if not current_user.hospital_id:
        return False
    return str(current_user.hospital_id) == str(target_hospital_id)
