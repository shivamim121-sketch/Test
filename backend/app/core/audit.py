"""
Ojas HealthTech - Audit Logging
NABH Compliant: Logs every privileged action with IP, user agent, timestamp.
"""

import logging
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.audit_log import AuditLog

logger = logging.getLogger(__name__)


async def log_audit(
    db: AsyncSession,
    user_id: str,
    hospital_id: str | None,
    action: str,
    resource: str,
    resource_id: str,
    ip_address: str,
    user_agent: str,
    success: bool = True,
    details: dict | None = None,
) -> None:
    """
    Log an auditable action.
    
    Args:
        db: Database session
        user_id: UUID of the user performing the action
        hospital_id: UUID of the hospital context
        action: Action type (CREATE, READ, UPDATE, DELETE, LOGIN, etc.)
        resource: Resource type (patients, checkins, escalations, etc.)
        resource_id: UUID of the affected resource
        ip_address: Client IP address
        user_agent: Client user agent string
        success: Whether the action succeeded
        details: Optional additional details
    """
    try:
        log = AuditLog(
            user_id=user_id,
            hospital_id=hospital_id,
            action=action,
            resource=resource,
            resource_id=resource_id,
            ip_address=ip_address or "unknown",
            user_agent=user_agent or "unknown",
            success=success,
            details=details or {},
            timestamp=datetime.now(timezone.utc),
        )
        db.add(log)
        # Don't commit here - let the caller manage the transaction
    except Exception as e:
        # Audit logging should never break the main operation
        logger.error(f"Failed to create audit log: {e}")


def get_client_info(request) -> tuple[str, str]:
    """Extract client IP and user agent from request."""
    # Handle forwarded headers for proxies
    forwarded_for = request.headers.get("x-forwarded-for", "")
    if forwarded_for:
        ip = forwarded_for.split(",")[0].strip()
    else:
        ip = request.client.host if request.client else "unknown"
    
    user_agent = request.headers.get("user-agent", "unknown")
    return ip, user_agent
