"""Projects CRUD — with district/state isolation enforced at object level."""
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Project, UserRole
from app.security.auth import get_current_user, require_roles, verify_project_access
from app.schemas.schemas import ProjectCreate, ProjectUpdate, ProjectOut, ProjectListOut
from app.services.audit import log_event

router = APIRouter(prefix="/projects", tags=["Projects"])


def _get_project_or_404(project_id: int, db: Session) -> Project:
    p = db.query(Project).filter(Project.id == project_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Project not found")
    return p


@router.post("", response_model=ProjectOut, status_code=201, summary="Register a new land acquisition project")
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN, UserRole.STATE_OFFICER)),
):
    if db.query(Project).filter(Project.project_id == payload.project_id).first():
        raise HTTPException(status_code=409, detail="project_id already exists")
    project = Project(**payload.model_dump())
    db.add(project)
    db.flush()
    log_event(db, "CREATE", "Project", project.id, current_user.id,
              new_value={"project_id": project.project_id, "state": project.state})
    db.commit()
    db.refresh(project)
    return project


@router.get("", response_model=ProjectListOut, summary="List projects with pagination and filters")
def list_projects(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    state: Optional[str] = None,
    district: Optional[str] = None,
    risk_category: Optional[str] = None,
    current_stage: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    q = db.query(Project)
    # District/state isolation
    if current_user.role == UserRole.STATE_OFFICER and current_user.state_scope:
        q = q.filter(Project.state == current_user.state_scope)
    if current_user.role == UserRole.DISTRICT_OFFICER and current_user.district_scope:
        q = q.filter(Project.district == current_user.district_scope)
    # Optional filters
    if state:
        q = q.filter(Project.state == state)
    if district:
        q = q.filter(Project.district == district)
    if current_stage:
        q = q.filter(Project.current_stage == current_stage)

    total = q.count()
    items = q.order_by(Project.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return ProjectListOut(total=total, page=page, page_size=page_size, items=items)


@router.get("/{project_id}", response_model=ProjectOut, summary="Get project detail")
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    p = _get_project_or_404(project_id, db)
    verify_project_access(p, current_user)
    return p


@router.patch("/{project_id}", response_model=ProjectOut, summary="Partially update project metadata")
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN, UserRole.STATE_OFFICER, UserRole.DISTRICT_OFFICER)),
):
    p = _get_project_or_404(project_id, db)
    verify_project_access(p, current_user)
    old = p.__dict__.copy()
    for field, val in payload.model_dump(exclude_none=True).items():
        setattr(p, field, val)
    p.updated_at = datetime.now(timezone.utc)
    log_event(db, "UPDATE", "Project", project_id, current_user.id,
              old_value={k: v for k, v in old.items() if not k.startswith("_")},
              new_value=payload.model_dump(exclude_none=True))
    db.commit()
    db.refresh(p)
    return p


@router.delete("/{project_id}", status_code=204, summary="Delete project (ADMIN only)")
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN)),
):
    p = _get_project_or_404(project_id, db)
    log_event(db, "DELETE", "Project", project_id, current_user.id,
              old_value={"project_id": p.project_id})
    db.delete(p)
    db.commit()
