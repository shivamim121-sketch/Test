"""
Ojas HealthTech - Role-Based Access Control (RBAC)
4-tier role hierarchy with granular permission system.
"""

from enum import Enum
from fastapi import HTTPException, Request, Depends, status
from app.core.security import decode_token


class Permission(str, Enum):
    """Granular permissions for the system."""
    PATIENT_CREATE = "patient:create"
    PATIENT_READ = "patient:read"
    PATIENT_UPDATE = "patient:update"
    PATIENT_DELETE = "patient:delete"
    REPORT_GENERATE = "report:generate"
    USER_MANAGE = "user:manage"
    HOSPITAL_MANAGE = "hospital:manage"
    ESCALATION_RESOLVE = "escalation:resolve"
    SETTINGS_MANAGE = "settings:manage"


# Role-to-permission mapping
PERMISSION_MAP = {
    "SUPER_ADMIN": list(Permission),
    "HOSPITAL_ADMIN": [
        Permission.PATIENT_CREATE, Permission.PATIENT_READ,
        Permission.PATIENT_UPDATE, Permission.REPORT_GENERATE,
        Permission.USER_MANAGE, Permission.ESCALATION_RESOLVE,
        Permission.SETTINGS_MANAGE,
    ],
    "COORDINATOR": [
        Permission.PATIENT_CREATE, Permission.PATIENT_READ,
        Permission.PATIENT_UPDATE, Permission.ESCALATION_RESOLVE,
    ],
    "DOCTOR": [
        Permission.PATIENT_READ, Permission.REPORT_GENERATE,
        Permission.ESCALATION_RESOLVE,
    ],
}


class CurrentUser:
    """Authenticated user with permission checking."""
    
    def __init__(self, user_id: str, email: str, role: str, hospital_id: str | None, full_name: str = ""):
        self.user_id = user_id
        self.email = email
        self.role = role
        self.hospital_id = hospital_id
        self.full_name = full_name
    
    def has_permission(self, permission: Permission) -> bool:
        """Check if user has a specific permission."""
        perms = PERMISSION_MAP.get(self.role, [])
        return permission in perms
    
    def has_any_permission(self, permissions: list[Permission]) -> bool:
        """Check if user has any of the given permissions."""
        return any(self.has_permission(p) for p in permissions)
    
    def is_superadmin(self) -> bool:
        """Check if user is super admin."""
        return self.role == "SUPER_ADMIN"
    
    def is_hospital_admin(self) -> bool:
        """Check if user is hospital admin."""
        return self.role == "HOSPITAL_ADMIN"
    
    def require_hospital(self) -> str | None:
        """Get hospital ID or raise if not available for non-superadmin."""
        if self.is_superadmin():
            return self.hospital_id
        if not self.hospital_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Hospital context required for this operation"
            )
        return self.hospital_id
    
    def to_dict(self) -> dict:
        """Serialize user info."""
        return {
            "user_id": self.user_id,
            "email": self.email,
            "role": self.role,
            "hospital_id": self.hospital_id,
            "full_name": self.full_name,
        }


async def get_current_user(request: Request) -> CurrentUser:
    """Extract and validate the current user from the request."""
    auth = request.headers.get("authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization header",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    token = auth.replace("Bearer ", "").strip()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Empty token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    payload = decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    user_id = payload.get("user_id")
    role = payload.get("role")
    
    if not user_id or not role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed token payload"
        )
    
    user = CurrentUser(
        user_id=user_id,
        email=payload.get("email", ""),
        role=role,
        hospital_id=payload.get("hospital_id"),
        full_name=payload.get("full_name", ""),
    )
    
    # Store in request state for middleware access
    request.state.user_id = user_id
    request.state.role = role
    request.state.hospital_id = user.hospital_id
    request.state.user = user
    
    return user


def require_permission(permission: Permission):
    """Dependency factory to require a specific permission."""
    async def checker(current_user: CurrentUser = Depends(get_current_user)):
        if not current_user.has_permission(permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission.value} required"
            )
        return current_user
    return checker


def require_superadmin(current_user: CurrentUser = Depends(get_current_user)):
    """Dependency to require super admin role."""
    if not current_user.is_superadmin():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Superadmin access required"
        )
    return current_user
