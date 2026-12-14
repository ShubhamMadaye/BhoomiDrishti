"""Analytics endpoints — KPI summary, risk distribution, trends, model monitoring."""
from typing import List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from app.database import get_db
from app.models.models import Project, Prediction, Alert, ModelVersion, RiskCategory
from app.security.auth import get_current_user
from app.schemas.schemas import KPISummary, RiskDistributionItem, TrendItem, ModelStatusOut
from app.services.ml_engine import MLEngine
from app.config import settings

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/kpi", response_model=KPISummary, summary="Executive KPI dashboard summary")
def get_kpi(
    state: Optional[str] = None,
    district: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    from app.models.models import UserRole
    # Scoping
    pq = db.query(Project)
    if current_user.role == UserRole.STATE_OFFICER and current_user.state_scope:
        pq = pq.filter(Project.state == current_user.state_scope)
    if current_user.role == UserRole.DISTRICT_OFFICER and current_user.district_scope:
        pq = pq.filter(Project.district == current_user.district_scope)
    if state:
        pq = pq.filter(Project.state == state)
    if district:
        pq = pq.filter(Project.district == district)

    project_ids = [p.id for p in pq.all()]
    total_projects = len(project_ids)

    # Latest prediction per project using subquery
    latest_pred_ids = []
    for pid in project_ids:
        lp = (
            db.query(Prediction.id)
            .filter(Prediction.project_id == pid)
            .order_by(Prediction.created_at.desc())
            .first()
        )
        if lp:
            latest_pred_ids.append(lp[0])

    if latest_pred_ids:
        preds = db.query(Prediction).filter(Prediction.id.in_(latest_pred_ids)).all()
        high = sum(1 for p in preds if p.risk_category == RiskCategory.HIGH)
        medium = sum(1 for p in preds if p.risk_category == RiskCategory.MEDIUM)
        low = sum(1 for p in preds if p.risk_category == RiskCategory.LOW)
        avg_prob = round(sum(p.delay_probability for p in preds) / len(preds), 3)
        avg_score = round(sum(p.risk_score for p in preds) / len(preds), 1)
    else:
        high = medium = low = 0
        avg_prob = avg_score = 0.0

    unassessed = total_projects - (high + medium + low)

    # Alerts
    aq = db.query(Alert)
    if project_ids:
        aq = aq.filter(Alert.project_id.in_(project_ids))
    total_alerts = aq.count()
    unacked = aq.filter(Alert.is_acknowledged == False).count()

    return KPISummary(
        total_projects=total_projects,
        high_risk_count=high,
        medium_risk_count=medium,
        low_risk_count=low,
        unassessed_count=max(0, unassessed),
        avg_delay_probability=avg_prob,
        avg_risk_score=avg_score,
        total_alerts=total_alerts,
        unacknowledged_alerts=unacked,
        disclaimer=settings.DATASET_DISCLAIMER,
    )


@router.get("/risk-distribution", response_model=List[RiskDistributionItem],
            summary="Risk category distribution across latest predictions")
def risk_distribution(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    from app.models.models import UserRole
    pq = db.query(Project)
    if current_user.role == UserRole.STATE_OFFICER and current_user.state_scope:
        pq = pq.filter(Project.state == current_user.state_scope)
    if current_user.role == UserRole.DISTRICT_OFFICER and current_user.district_scope:
        pq = pq.filter(Project.district == current_user.district_scope)

    all_projects = pq.all()
    counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0, "UNASSESSED": 0}
    for p in all_projects:
        lp = db.query(Prediction).filter(Prediction.project_id == p.id).order_by(Prediction.created_at.desc()).first()
        cat = lp.risk_category.value if lp else "UNASSESSED"
        counts[cat] = counts.get(cat, 0) + 1

    total = sum(counts.values()) or 1
    return [
        RiskDistributionItem(risk_category=k, count=v, pct=round(100 * v / total, 1))
        for k, v in counts.items()
    ]


@router.get("/trends", response_model=List[TrendItem], summary="Monthly average risk score trend")
def trends(
    months: int = Query(default=6, ge=1, le=24),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    from sqlalchemy import extract
    rows = (
        db.query(
            func.strftime("%Y-%m", Prediction.created_at).label("month"),
            func.avg(Prediction.risk_score).label("avg_risk"),
            func.count(Prediction.id).label("count"),
        )
        .group_by("month")
        .order_by("month")
        .limit(months)
        .all()
    )
    return [TrendItem(month=r.month or "N/A", avg_risk_score=round(r.avg_risk or 0, 1), prediction_count=r.count) for r in rows]


@router.get("/model-status", response_model=ModelStatusOut, summary="ML model health and version info")
def model_status(current_user=Depends(get_current_user)):
    engine = MLEngine.get()
    return ModelStatusOut(**engine.status)


@router.get("/global-drivers", summary="Global SHAP-based top risk drivers")
def global_drivers(
    top_k: int = Query(default=8, ge=1, le=20),
    current_user=Depends(get_current_user),
):
    engine = MLEngine.get()
    return {
        "drivers": engine.get_global_drivers(top_k=top_k),
        "is_synthetic_evaluation": True,
        "disclaimer": settings.DATASET_DISCLAIMER,
    }


@router.get('/kpis', summary='Mobile-friendly KPI summary')
def get_kpis_mobile(
    state=None, district=None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    from app.models.models import UserRole
    pq = db.query(Project)
    if current_user.role == UserRole.STATE_OFFICER and current_user.state_scope:
        pq = pq.filter(Project.state == current_user.state_scope)
    if current_user.role == UserRole.DISTRICT_OFFICER and current_user.district_scope:
        pq = pq.filter(Project.district == current_user.district_scope)
    if state: pq = pq.filter(Project.state == state)
    if district: pq = pq.filter(Project.district == district)
    project_ids = [p.id for p in pq.all()]
    high = medium = low = 0
    latest_pred_ids = []
    for pid in project_ids:
        lp = db.query(Prediction.id).filter(Prediction.project_id == pid).order_by(Prediction.created_at.desc()).first()
        if lp: latest_pred_ids.append(lp[0])
    if latest_pred_ids:
        preds = db.query(Prediction).filter(Prediction.id.in_(latest_pred_ids)).all()
        high = sum(1 for p in preds if p.risk_category == RiskCategory.HIGH)
        medium = sum(1 for p in preds if p.risk_category == RiskCategory.MEDIUM)
        low = sum(1 for p in preds if p.risk_category == RiskCategory.LOW)
    aq = db.query(Alert)
    if project_ids: aq = aq.filter(Alert.project_id.in_(project_ids))
    unack = aq.filter(Alert.is_acknowledged == False).count()
    return {'total_projects': len(project_ids), 'high_risk_projects': high, 'medium_risk_projects': medium, 'low_risk_projects': low, 'unack_alerts': unack, 'disclaimer': settings.DATASET_DISCLAIMER}

