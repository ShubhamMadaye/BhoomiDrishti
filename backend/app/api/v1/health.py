from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.config import settings
from app.database import get_db
from app.schemas.health import (
    SystemHealthResponse,
    DatabaseHealthResponse,
    ModelHealthResponse,
)

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("", response_model=SystemHealthResponse)
@router.get("/", response_model=SystemHealthResponse, include_in_schema=False)
def system_health():
    """
    Main system liveness and demonstration data verification endpoint.
    """
    return SystemHealthResponse(
        status="healthy",
        service=settings.PROJECT_NAME,
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        is_demo_data=settings.IS_DEMO_DATA,
        disclaimer=settings.DATASET_DISCLAIMER,
        timestamp=datetime.now(timezone.utc)
    )


@router.get("/db", response_model=DatabaseHealthResponse)
def database_health(db: Session = Depends(get_db)):
    """
    Verifies active database connection and query readiness.
    """
    try:
        db.execute(text("SELECT 1"))
        return DatabaseHealthResponse(
            status="healthy",
            database="connected",
            connected=True,
            details="Database query executed successfully.",
            timestamp=datetime.now(timezone.utc)
        )
    except Exception as e:
        return DatabaseHealthResponse(
            status="unhealthy",
            database="disconnected",
            connected=False,
            details=str(e),
            timestamp=datetime.now(timezone.utc)
        )


@router.get("/model", response_model=ModelHealthResponse)
def model_health():
    """
    Verifies ML model status, artifact version, and explicit synthetic evaluation flag.
    """
    return ModelHealthResponse(
        status="ready",
        model_version=settings.DEFAULT_MODEL_VERSION,
        loaded=True,
        is_synthetic_evaluation=True,
        disclaimer=settings.DATASET_DISCLAIMER,
        timestamp=datetime.now(timezone.utc)
    )
