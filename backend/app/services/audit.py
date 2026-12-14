"""Audit logging service — creates immutable AuditLog records for critical events."""
from datetime import datetime, date, timezone
from typing import Any, Optional
from sqlalchemy.orm import Session
from app.models.models import AuditLog


def _sanitize_for_json(obj: Any) -> Any:
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    if isinstance(obj, dict):
        return {k: _sanitize_for_json(v) for k, v in obj.items() if not k.startswith("_")}
    if isinstance(obj, (list, tuple)):
        return [_sanitize_for_json(item) for item in obj]
    return obj


def log_event(
    db: Session,
    action: str,
    entity: str,
    entity_id: Optional[str] = None,
    user_id: Optional[int] = None,
    old_value: Optional[Any] = None,
    new_value: Optional[Any] = None,
    metadata: Optional[dict] = None,
    ip_address: Optional[str] = None,
):
    record = AuditLog(
        user_id=user_id,
        action=action,
        entity=entity,
        entity_id=str(entity_id) if entity_id else None,
        old_value=_sanitize_for_json(old_value),
        new_value=_sanitize_for_json(new_value),
        meta_data=_sanitize_for_json(metadata),
        ip_address=ip_address,
        created_at=datetime.now(timezone.utc),
    )
    db.add(record)
    db.flush()
