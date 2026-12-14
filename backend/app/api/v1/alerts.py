"""Alerts — list, filter by severity, acknowledge."""
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Alert, Project, AlertSeverity, UserRole
from app.security.auth import get_current_user, verify_project_access
from app.schemas.schemas import AlertOut

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("", response_model=List[AlertOut], summary="List all alerts accessible to the current user")
def list_alerts(
    severity: Optional[str] = None,
    acknowledged: Optional[bool] = None,
    unacknowledged: Optional[bool] = None,
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    from app.models.models import UserRole
    q = db.query(Alert)
    # Scope by district/state
    if current_user.role == UserRole.DISTRICT_OFFICER and current_user.district_scope:
        q = q.join(Project).filter(Project.district == current_user.district_scope)
    elif current_user.role == UserRole.STATE_OFFICER and current_user.state_scope:
        q = q.join(Project).filter(Project.state == current_user.state_scope)

    if severity:
        try:
            q = q.filter(Alert.severity == AlertSeverity(severity))
        except ValueError:
            raise HTTPException(status_code=422, detail=f"Invalid severity: {severity}")
    if unacknowledged is True:
        q = q.filter(Alert.is_acknowledged == False)  # noqa: E712
    elif acknowledged is not None:
        q = q.filter(Alert.is_acknowledged == acknowledged)

    return q.order_by(Alert.created_at.desc()).limit(limit).all()


@router.get("/project/{project_id}", response_model=List[AlertOut], summary="Alerts for a project")
def project_alerts(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    verify_project_access(project, current_user)
    return db.query(Alert).filter(Alert.project_id == project_id).order_by(Alert.created_at.desc()).all()


@router.patch("/{alert_id}/acknowledge", response_model=AlertOut, summary="Acknowledge an alert")
def acknowledge_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.is_acknowledged = True
    alert.acknowledged_by = current_user.id
    alert.acknowledged_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(alert)
    return alert
