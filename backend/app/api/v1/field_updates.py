"""Field updates with idempotency (offline sync support), evidence upload, and automatic risk recalculation."""
import os
import uuid
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import FieldUpdate, Project, UserRole, Intervention, InterventionStatus, Evidence
from app.security.auth import get_current_user, require_roles, verify_project_access
from app.schemas.schemas import FieldUpdateCreate, FieldUpdateOut, EvidenceCreate, EvidenceOut
from app.services.audit import log_event
from app.services.ml_engine import MLEngine

router = APIRouter(prefix="/field-updates", tags=["Field Updates"])

ALLOWED_EVIDENCE_TYPES = {"image/jpeg", "image/png", "image/webp", "application/pdf"}
MAX_EVIDENCE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


@router.post("", response_model=FieldUpdateOut, status_code=201,
             summary="Submit a field update. Triggers risk recalculation (Closed-Loop workflow).")
def submit_field_update(
    payload: FieldUpdateCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN, UserRole.STATE_OFFICER, UserRole.DISTRICT_OFFICER)),
):
    # Idempotency check for offline sync
    if payload.local_idempotency_key:
        existing = db.query(FieldUpdate).filter(
            FieldUpdate.local_idempotency_key == payload.local_idempotency_key
        ).first()
        if existing:
            return existing

    project = db.query(Project).filter(Project.id == payload.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    verify_project_access(project, current_user)

    # Validate intervention linkage if provided
    intervention = None
    if payload.intervention_id:
        intervention = db.query(Intervention).filter(
            Intervention.id == payload.intervention_id,
            Intervention.project_id == project.id
        ).first()
        if not intervention:
            raise HTTPException(status_code=404, detail="Associated intervention not found for this project")

    fu = FieldUpdate(
        project_id=payload.project_id,
        intervention_id=payload.intervention_id,
        submitted_by=current_user.id,
        update_notes=payload.update_notes,
        current_stage=payload.current_stage,
        documentation_completion_pct=payload.documentation_completion_pct,
        compensation_progress_pct=payload.compensation_progress_pct,
        rehabilitation_progress_pct=payload.rehabilitation_progress_pct,
        approval_delay_days=payload.approval_delay_days,
        legal_dispute_count=payload.legal_dispute_count,
        submission_latitude=payload.submission_latitude,
        submission_longitude=payload.submission_longitude,
        is_offline_sync=payload.is_offline_sync,
        local_idempotency_key=payload.local_idempotency_key or str(uuid.uuid4()),
        created_at=datetime.now(timezone.utc),
    )
    db.add(fu)
    db.flush()

    # Apply field updates to project model
    old_risk = None
    if payload.current_stage:
        project.current_stage = payload.current_stage
    if payload.documentation_completion_pct is not None:
        project.documentation_completion_pct = payload.documentation_completion_pct
    if payload.compensation_progress_pct is not None:
        project.compensation_progress_pct = payload.compensation_progress_pct
    if payload.rehabilitation_progress_pct is not None:
        project.rehabilitation_progress_pct = payload.rehabilitation_progress_pct
    if payload.approval_delay_days is not None:
        project.approval_delay_days = payload.approval_delay_days
    if payload.legal_dispute_count is not None:
        project.legal_dispute_count = payload.legal_dispute_count
    project.updated_at = datetime.now(timezone.utc)

    # Closed-loop: update intervention status where appropriate
    if intervention:
        old_status = intervention.status.value
        # If progress is reported on an OPEN or ASSIGNED intervention, advance it to IN_PROGRESS
        if intervention.status in (InterventionStatus.OPEN, InterventionStatus.ASSIGNED):
            intervention.status = InterventionStatus.IN_PROGRESS
            intervention.updated_at = datetime.now(timezone.utc)
            log_event(
                db, "STATUS_TRANSITION", "Intervention", intervention.id, current_user.id,
                old_value={"status": old_status},
                new_value={"status": intervention.status.value, "reason": "Field update milestone submitted"}
            )

    # Trigger live risk recalculation
    engine = MLEngine.get()
    if engine.loaded:
        from app.api.v1.predictions import _project_to_dict
        from app.models.models import Prediction, RiskCategory
        from app.services.alert_engine import generate_risk_alerts

        latest_pred = (
            db.query(Prediction)
            .filter(Prediction.project_id == project.id)
            .order_by(Prediction.created_at.desc())
            .first()
        )
        old_risk = latest_pred.risk_score if latest_pred else None
        result = engine.predict(_project_to_dict(project))
        new_risk = result["risk_score"]
        fu.triggered_recalculation = True
        fu.recalculation_risk_delta = round(new_risk - old_risk, 1) if old_risk is not None else None

        # Non-causal disclaimer (Permanent Rule 14 & Phase 7 requirement)
        non_causal_disclaimer = (
            "Prototype demonstration using synthetic data. "
            "Recalculation reflects model re-evaluation based on updated input metrics; "
            "it does not claim empirical causal effectiveness."
        )

        # Persist new prediction
        new_pred = Prediction(
            project_id=project.id,
            model_version=result["model_version"],
            model_artifact_hash=result["model_artifact_hash"],
            delay_probability=result["delay_probability"],
            risk_score=new_risk,
            risk_category=RiskCategory(result["risk_category"]),
            predicted_delay_days=result["predicted_delay_days"],
            is_synthetic_evaluation=True,
            disclaimer=non_causal_disclaimer,
            created_at=datetime.now(timezone.utc),
        )
        db.add(new_pred)
        db.flush()
        generate_risk_alerts(db, project, new_pred, old_risk)

    log_event(
        db, "FIELD_UPDATE", "FieldUpdate", fu.id, current_user.id,
        new_value={
            "update_notes": payload.update_notes,
            "triggered_recalculation": fu.triggered_recalculation,
            "recalculation_risk_delta": fu.recalculation_risk_delta,
            "intervention_id": payload.intervention_id,
        }
    )
    db.commit()
    db.refresh(fu)
    return fu


@router.get("/project/{project_id}", response_model=List[FieldUpdateOut],
            summary="List field updates for a project")
def list_field_updates(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    verify_project_access(project, current_user)
    return db.query(FieldUpdate).filter(FieldUpdate.project_id == project_id).order_by(FieldUpdate.created_at.desc()).all()


# ============================================================
# Evidence Endpoints (Phase 7 & Phase 9 Security)
# ============================================================
@router.post("/{field_update_id}/evidence", response_model=EvidenceOut, status_code=201,
             summary="Attach verified evidence to a field update")
def upload_evidence(
    field_update_id: int,
    payload: EvidenceCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN, UserRole.STATE_OFFICER, UserRole.DISTRICT_OFFICER)),
):
    fu = db.query(FieldUpdate).filter(FieldUpdate.id == field_update_id).first()
    if not fu:
        raise HTTPException(status_code=404, detail="Field update not found")

    project = db.query(Project).filter(Project.id == fu.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    verify_project_access(project, current_user)

    # File validation: MIME type check
    if payload.file_type not in ALLOWED_EVIDENCE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type '{payload.file_type}'. Allowed: {list(ALLOWED_EVIDENCE_TYPES)}"
        )

    # File size validation
    if payload.file_size_bytes and payload.file_size_bytes > MAX_EVIDENCE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {MAX_EVIDENCE_SIZE_BYTES // (1024 * 1024)}MB"
        )

    # Prevent path traversal: generate safe, sanitized file storage name
    ext = os.path.splitext(payload.file_name)[1].lower()
    if not ext:
        ext = ".bin"
    safe_name = f"{uuid.uuid4().hex}{ext}"

    ev = Evidence(
        field_update_id=fu.id,
        file_name=os.path.basename(payload.file_name),
        safe_file_name=safe_name,
        file_type=payload.file_type,
        file_size_bytes=payload.file_size_bytes,
        notes=payload.notes,
        capture_latitude=payload.capture_latitude,
        capture_longitude=payload.capture_longitude,
        created_at=datetime.now(timezone.utc),
    )
    db.add(ev)
    db.flush()

    log_event(
        db, "EVIDENCE_UPLOAD", "Evidence", ev.id, current_user.id,
        new_value={
            "field_update_id": fu.id,
            "file_name": ev.file_name,
            "safe_file_name": ev.safe_file_name,
            "file_type": ev.file_type,
        }
    )
    db.commit()
    db.refresh(ev)
    return ev


@router.get("/{field_update_id}/evidence", response_model=List[EvidenceOut],
            summary="List evidence attachments for a field update")
def list_evidence(
    field_update_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    fu = db.query(FieldUpdate).filter(FieldUpdate.id == field_update_id).first()
    if not fu:
        raise HTTPException(status_code=404, detail="Field update not found")

    project = db.query(Project).filter(Project.id == fu.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    verify_project_access(project, current_user)

    return db.query(Evidence).filter(Evidence.field_update_id == field_update_id).order_by(Evidence.created_at.asc()).all()
