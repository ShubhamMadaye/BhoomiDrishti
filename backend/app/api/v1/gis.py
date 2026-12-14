"""GIS endpoints — GeoJSON FeatureCollection for map overlays. Synthetic coordinates labelled."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Project, Prediction, RiskCategory
from app.security.auth import get_current_user
from app.schemas.schemas import GISCollection, GISFeature
from app.config import settings

router = APIRouter(prefix="/gis", tags=["GIS"])

_GIS_DISCLAIMER = "DEMONSTRATION DATA — Synthetic Coordinates. Not real survey boundaries or acquired parcels."


@router.get("/projects", response_model=GISCollection, summary="GeoJSON of all projects with risk overlay")
def gis_projects(
    state: Optional[str] = None,
    risk_category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    from app.models.models import UserRole
    q = db.query(Project).filter(Project.latitude.isnot(None), Project.longitude.isnot(None))
    if current_user.role == UserRole.DISTRICT_OFFICER and current_user.district_scope:
        q = q.filter(Project.district == current_user.district_scope)
    elif current_user.role == UserRole.STATE_OFFICER and current_user.state_scope:
        q = q.filter(Project.state == current_user.state_scope)
    if state:
        q = q.filter(Project.state == state)

    projects = q.all()
    features = []
    for p in projects:
        # Get latest prediction for this project
        latest = (
            db.query(Prediction)
            .filter(Prediction.project_id == p.id)
            .order_by(Prediction.created_at.desc())
            .first()
        )
        risk_cat = latest.risk_category.value if latest else "UNASSESSED"
        risk_score = latest.risk_score if latest else None

        if risk_category and risk_cat != risk_category:
            continue

        feature = GISFeature(
            geometry={"type": "Point", "coordinates": [p.longitude, p.latitude]},
            properties={
                "id": p.id,
                "project_id": p.project_id,
                "project_name": p.project_name,
                "project_type": p.project_type,
                "state": p.state,
                "district": p.district,
                "land_area_ha": p.land_area_ha,
                "affected_families": p.affected_families,
                "current_stage": p.current_stage,
                "risk_category": risk_cat,
                "risk_score": risk_score,
                "is_synthetic": p.is_synthetic,
                "coordinates_disclaimer": _GIS_DISCLAIMER,
                "dataset_disclaimer": settings.DATASET_DISCLAIMER,
            }
        )
        features.append(feature)

    return GISCollection(
        features=features,
        metadata={
            "total": len(features),
            "coordinates_disclaimer": _GIS_DISCLAIMER,
            "dataset_disclaimer": settings.DATASET_DISCLAIMER,
        }
    )
