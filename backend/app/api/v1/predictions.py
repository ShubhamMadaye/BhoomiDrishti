"""
Predictions router — performs real ML inference from trained artifacts.
No hardcoded predictions. Connects to MLEngine singleton.
"""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import (
    Project, Prediction, RiskFactor, Recommendation,
    RiskCategory, UserRole
)
from app.security.auth import get_current_user, verify_project_access
from app.schemas.schemas import PredictionOut, RiskFactorOut, RecommendationOut
from app.services.ml_engine import MLEngine
from app.services.recommendation_engine import generate_recommendations
from app.services.alert_engine import generate_risk_alerts
from app.services.audit import log_event
from app.config import settings

router = APIRouter(prefix="/predictions", tags=["Predictions"])


def _project_to_dict(project: Project) -> dict:
    """Builds the feature input dict from a Project ORM object."""
    return {
        "project_type": project.project_type,
        "state": project.state,
        "district": project.district,
        "land_area_ha": project.land_area_ha,
        "affected_families": project.affected_families,
        "notification_status": project.notification_status or "Issued",
        "documentation_completion_pct": project.documentation_completion_pct,
        "approval_status": project.approval_status or "Under Review",
        "approval_delay_days": project.approval_delay_days,
        "compensation_status": project.compensation_status or "Not Started",
        "compensation_progress_pct": project.compensation_progress_pct,
        "legal_dispute_count": project.legal_dispute_count,
        "legal_dispute_status": project.legal_dispute_status,
        "possession_status": project.possession_status or "Not Commenced",
        "rehabilitation_progress_pct": project.rehabilitation_progress_pct,
        "stakeholder_responsiveness_score": project.stakeholder_responsiveness_score,
        "historical_authority_performance_score": project.historical_authority_performance_score,
        "project_start_date": project.project_start_date or "2021-01-01",
        "planned_completion_date": project.planned_completion_date or "2024-01-01",
    }


@router.post("/run/{project_db_id}", response_model=PredictionOut, status_code=201,
             summary="Run ML prediction for a project and persist results")
def run_prediction(
    project_db_id: int = Path(..., description="Internal DB id of the project"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_db_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    verify_project_access(project, current_user)

    engine = MLEngine.get()
    if not engine.loaded:
        raise HTTPException(status_code=503, detail="ML model artifacts not loaded. Ensure training pipeline has run.")

    # Real inference
    project_data = _project_to_dict(project)
    result = engine.predict(project_data)
    drivers = engine.explain(project_data, top_k=6)
    recs = generate_recommendations(project_data)

    # Previous risk score for alert delta
    previous = (
        db.query(Prediction)
        .filter(Prediction.project_id == project.id)
        .order_by(Prediction.created_at.desc())
        .first()
    )
    previous_risk_score = previous.risk_score if previous else None

    # Persist Prediction
    prediction = Prediction(
        project_id=project.id,
        model_version=result["model_version"],
        model_artifact_hash=result["model_artifact_hash"],
        delay_probability=result["delay_probability"],
        risk_score=result["risk_score"],
        risk_category=RiskCategory(result["risk_category"]),
        predicted_delay_days=result["predicted_delay_days"],
        data_completeness_pct=project.data_completeness_pct,
        is_synthetic_evaluation=True,
        disclaimer=settings.DATASET_DISCLAIMER,
        created_at=datetime.now(timezone.utc),
    )
    db.add(prediction)
    db.flush()

    # Persist RiskFactors
    for driver in drivers:
        rf = RiskFactor(
            project_id=project.id,
            prediction_id=prediction.id,
            feature_name=driver["feature"],
            display_name=driver["display_name"],
            attribution_score=driver["attribution_score"],
            direction=driver["direction"],
            explanation=driver["explanation"],
            rank=driver["rank"],
        )
        db.add(rf)

    # Persist Recommendations
    for rec in recs:
        r = Recommendation(
            project_id=project.id,
            prediction_id=prediction.id,
            risk_driver=rec["risk_driver"],
            condition=rec["condition"],
            recommendation_text=rec["recommendation_text"],
            priority=rec["priority"],
            responsible_role=rec["responsible_role"],
        )
        db.add(r)

    # Alerts
    generate_risk_alerts(db, project, prediction, previous_risk_score)

    # Update model version prediction counter
    from app.models.models import ModelVersion
    mv = db.query(ModelVersion).filter(ModelVersion.version == result["model_version"]).first()
    if mv:
        mv.prediction_count = (mv.prediction_count or 0) + 1

    log_event(db, "PREDICT", "Prediction", prediction.id, current_user.id,
              new_value={"risk_score": result["risk_score"], "risk_category": result["risk_category"]})
    db.commit()
    db.refresh(prediction)

    return PredictionOut(
        id=prediction.id,
        project_id=project.id,
        delay_probability=prediction.delay_probability,
        risk_score=prediction.risk_score,
        risk_category=prediction.risk_category.value,
        predicted_delay_days=prediction.predicted_delay_days,
        model_version=prediction.model_version,
        model_artifact_hash=prediction.model_artifact_hash,
        is_synthetic_evaluation=prediction.is_synthetic_evaluation,
        disclaimer=prediction.disclaimer,
        risk_factors=[RiskFactorOut(**d) for d in drivers],
        recommendations=[RecommendationOut(
            risk_driver=r["risk_driver"],
            recommendation_text=r["recommendation_text"],
            priority=r["priority"],
            responsible_role=r.get("responsible_role"),
        ) for r in recs],
        created_at=prediction.created_at,
    )


@router.get("/project/{project_db_id}", response_model=list[PredictionOut],
            summary="List all predictions for a project")
def list_predictions(
    project_db_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_db_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    verify_project_access(project, current_user)

    preds = (
        db.query(Prediction)
        .filter(Prediction.project_id == project.id)
        .order_by(Prediction.created_at.desc())
        .all()
    )
    out = []
    for pred in preds:
        rfs = db.query(RiskFactor).filter(RiskFactor.prediction_id == pred.id).all()
        recs = db.query(Recommendation).filter(Recommendation.prediction_id == pred.id).all()
        out.append(PredictionOut(
            id=pred.id,
            project_id=project.id,
            delay_probability=pred.delay_probability,
            risk_score=pred.risk_score,
            risk_category=pred.risk_category.value,
            predicted_delay_days=pred.predicted_delay_days,
            model_version=pred.model_version,
            model_artifact_hash=pred.model_artifact_hash,
            is_synthetic_evaluation=pred.is_synthetic_evaluation,
            disclaimer=pred.disclaimer,
            risk_factors=[RiskFactorOut(
                feature=rf.feature_name,
                display_name=rf.display_name,
                attribution_score=rf.attribution_score,
                direction=rf.direction,
                explanation=rf.explanation,
                rank=rf.rank,
            ) for rf in rfs],
            recommendations=[RecommendationOut(
                risk_driver=r.risk_driver,
                recommendation_text=r.recommendation_text,
                priority=r.priority,
                responsible_role=r.responsible_role,
            ) for r in recs],
            created_at=pred.created_at,
        ))
    return out


@router.get("/project/{project_db_id}/latest", response_model=PredictionOut,
            summary="Get latest prediction for a project")
def get_latest_prediction(
    project_db_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == project_db_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    verify_project_access(project, current_user)

    pred = (
        db.query(Prediction)
        .filter(Prediction.project_id == project.id)
        .order_by(Prediction.created_at.desc())
        .first()
    )
    if not pred:
        raise HTTPException(status_code=404, detail="No predictions found for this project")

    rfs = db.query(RiskFactor).filter(RiskFactor.prediction_id == pred.id).all()
    recs = db.query(Recommendation).filter(Recommendation.prediction_id == pred.id).all()
    return PredictionOut(
        id=pred.id,
        project_id=project.id,
        delay_probability=pred.delay_probability,
        risk_score=pred.risk_score,
        risk_category=pred.risk_category.value,
        predicted_delay_days=pred.predicted_delay_days,
        model_version=pred.model_version,
        model_artifact_hash=pred.model_artifact_hash,
        is_synthetic_evaluation=pred.is_synthetic_evaluation,
        disclaimer=pred.disclaimer,
        risk_factors=[RiskFactorOut(
            feature=rf.feature_name,
            display_name=rf.display_name,
            attribution_score=rf.attribution_score,
            direction=rf.direction,
            explanation=rf.explanation,
            rank=rf.rank,
        ) for rf in rfs],
        recommendations=[RecommendationOut(
            risk_driver=r.risk_driver,
            recommendation_text=r.recommendation_text,
            priority=r.priority,
            responsible_role=r.responsible_role,
        ) for r in recs],
        created_at=pred.created_at,
    )


@router.get("/{prediction_id}", response_model=PredictionOut, summary="Get single prediction by ID")
def get_prediction(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    pred = db.query(Prediction).filter(Prediction.id == prediction_id).first()
    if not pred:
        raise HTTPException(status_code=404, detail="Prediction not found")
    project = db.query(Project).filter(Project.id == pred.project_id).first()
    verify_project_access(project, current_user)
    rfs = db.query(RiskFactor).filter(RiskFactor.prediction_id == pred.id).all()
    recs = db.query(Recommendation).filter(Recommendation.prediction_id == pred.id).all()
    return PredictionOut(
        id=pred.id,
        project_id=project.id,
        delay_probability=pred.delay_probability,
        risk_score=pred.risk_score,
        risk_category=pred.risk_category.value,
        predicted_delay_days=pred.predicted_delay_days,
        model_version=pred.model_version,
        model_artifact_hash=pred.model_artifact_hash,
        is_synthetic_evaluation=pred.is_synthetic_evaluation,
        disclaimer=pred.disclaimer,
        risk_factors=[RiskFactorOut(
            feature=rf.feature_name,
            display_name=rf.display_name,
            attribution_score=rf.attribution_score,
            direction=rf.direction,
            explanation=rf.explanation,
            rank=rf.rank,
        ) for rf in rfs],
        recommendations=[RecommendationOut(
            risk_driver=r.risk_driver,
            recommendation_text=r.recommendation_text,
            priority=r.priority,
            responsible_role=r.responsible_role,
        ) for r in recs],
        created_at=pred.created_at,
    )
