"""Interventions — create from recommendations, track status, assign officers."""
from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Intervention, Project, UserRole, InterventionStatus
from app.security.auth import get_current_user, require_roles, verify_project_access
from app.schemas.schemas import InterventionCreate, InterventionUpdate, InterventionOut
from app.services.audit import log_event

router = APIRouter(prefix="/interventions", tags=["Interventions"])


@router.post("", response_model=InterventionOut, status_code=201, summary="Create intervention for a project")
def create_intervention(
    payload: InterventionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN, UserRole.STATE_OFFICER, UserRole.DISTRICT_OFFICER)),
):
    project = db.query(Project).filter(Project.id == payload.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    verify_project_access(project, current_user)
    intervention = Intervention(**payload.model_dump())
    db.add(intervention)
    db.flush()
    log_event(db, "CREATE", "Intervention", intervention.id, current_user.id,
              new_value={"risk_factor": intervention.risk_factor, "priority": intervention.priority})
    db.commit()
    db.refresh(intervention)
    return intervention


@router.get("/project/{project_id}", response_model=List[InterventionOut], summary="List interventions for project")
def list_interventions(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    verify_project_access(project, current_user)
    return db.query(Intervention).filter(Intervention.project_id == project_id).order_by(Intervention.created_at.desc()).all()


@router.patch("/{intervention_id}", response_model=InterventionOut, summary="Update intervention status/notes")
def update_intervention(
    intervention_id: int,
    payload: InterventionUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN, UserRole.STATE_OFFICER, UserRole.DISTRICT_OFFICER)),
):
    i = db.query(Intervention).filter(Intervention.id == intervention_id).first()
    if not i:
        raise HTTPException(status_code=404, detail="Intervention not found")
    project = db.query(Project).filter(Project.id == i.project_id).first()
    verify_project_access(project, current_user)

    old_status = i.status.value
    if payload.status:
        try:
            i.status = InterventionStatus(payload.status)
        except ValueError:
            raise HTTPException(status_code=422, detail=f"Invalid status: {payload.status}")
    if payload.notes is not None:
        i.notes = payload.notes
    if payload.assigned_officer_id is not None:
        i.assigned_officer_id = payload.assigned_officer_id
    if payload.due_date is not None:
        i.due_date = payload.due_date
    i.updated_at = datetime.now(timezone.utc)

    log_event(db, "UPDATE", "Intervention", intervention_id, current_user.id,
              old_value={"status": old_status},
              new_value=payload.model_dump(exclude_none=True))
    db.commit()
    db.refresh(i)
    return i


@router.get('', response_model=List[InterventionOut], summary='List interventions (with optional project_id filter)')
def list_all_interventions(
    project_id: int = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    q = db.query(Intervention)
    if project_id:
        q = q.filter(Intervention.project_id == project_id)
    elif current_user.role == UserRole.DISTRICT_OFFICER and current_user.district_scope:
        proj_ids = [p.id for p in db.query(Project).filter(Project.district == current_user.district_scope).all()]
        q = q.filter(Intervention.project_id.in_(proj_ids))
    return q.order_by(Intervention.created_at.desc()).limit(100).all()

