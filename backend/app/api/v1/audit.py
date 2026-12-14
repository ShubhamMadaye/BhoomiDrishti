"""Audit logs — immutable history. ADMIN and STATE_OFFICER can view."""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import AuditLog, UserRole
from app.security.auth import require_roles
from app.schemas.schemas import AuditLogOut

router = APIRouter(prefix="/audit", tags=["Audit Logs"])


@router.get("", response_model=List[AuditLogOut], summary="Query audit logs (ADMIN/STATE_OFFICER)")
def list_audit_logs(
    entity: Optional[str] = None,
    action: Optional[str] = None,
    entity_id: Optional[str] = None,
    limit: int = Query(default=100, le=500),
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN, UserRole.STATE_OFFICER)),
):
    q = db.query(AuditLog)
    if entity:
        q = q.filter(AuditLog.entity == entity)
    if action:
        q = q.filter(AuditLog.action == action)
    if entity_id:
        q = q.filter(AuditLog.entity_id == entity_id)
    logs = q.order_by(AuditLog.created_at.desc()).offset(offset).limit(limit).all()
    return [
        AuditLogOut(
            id=log.id,
            user_id=log.user_id,
            action=log.action,
            entity=log.entity,
            entity_id=log.entity_id,
            old_value=log.old_value,
            new_value=log.new_value,
            meta_data=log.meta_data,
            ip_address=log.ip_address,
            created_at=log.created_at,
        )
        for log in logs
    ]

