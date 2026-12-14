"""
BhoomiDrishti — FastAPI Application Entry Point
SIH Problem Statement SIH26017

All predictions are computed from real ML inference on trained model artifacts.
All data is synthetic demonstration data.
"""

import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import create_tables
from app.api.v1 import api_router
from app.services.ml_engine import MLEngine

# ---------------------------------------------------------------------------
# Structured logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger("BhoomiDrishti")


# ---------------------------------------------------------------------------
# Lifespan (startup / shutdown)
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.PROJECT_NAME} v{settings.VERSION}")
    # Create tables (dev convenience; production uses Alembic)
    create_tables()
    # Seed admin user if DB is empty
    _seed_admin()
    # Warm ML engine
    engine = MLEngine.get()
    if engine.loaded:
        logger.info(f"ML Engine ready: model={engine.model_version}, features={len(engine.feature_names)}")
    else:
        logger.warning("ML Engine: artifacts not loaded — predictions will be unavailable until artifacts are present.")
    yield
    logger.info("BhoomiDrishti shutdown.")


def _seed_admin():
    """Create default users for web and mobile apps if not already present. For dev/demo bootstrapping."""
    from app.database import SessionLocal
    from app.models.models import User, UserRole
    from app.security.auth import hash_password
    db = SessionLocal()
    try:
        users_to_seed = [
            ("admin@bhoomidrishti.gov.in", "System Administrator", "BhoomiAdmin@2026", UserRole.ADMIN, None, None),
            ("admin@bhoomidrishti.gov", "System Administrator", "Admin123!", UserRole.ADMIN, None, None),
            ("state_mh@bhoomidrishti.gov.in", "State Officer (Maharashtra)", "OfficerPass123!", UserRole.STATE_OFFICER, "Maharashtra", None),
            ("district1@bhoomidrishti.gov", "District Officer (Pune)", "District123!", UserRole.DISTRICT_OFFICER, "Maharashtra", "Pune"),
            ("field1@bhoomidrishti.gov", "Field Investigator", "Field123!", UserRole.VIEWER, "Maharashtra", "Pune"),
        ]
        for email, name, pwd, role, state, district in users_to_seed:
            existing = db.query(User).filter(User.email == email).first()
            if not existing:
                u = User(
                    email=email,
                    full_name=name,
                    hashed_password=hash_password(pwd),
                    role=role,
                    state_scope=state,
                    district_scope=district,
                    is_active=True,
                )
                db.add(u)
                logger.info(f"Seeded user: {email}")
        db.commit()
    except Exception as e:
        logger.error(f"User seeding failed: {e}")
        db.rollback()
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------
app = FastAPI(
    title=settings.PROJECT_NAME,
    description=f"""
{settings.PROJECT_FULL_NAME}

**SIH Problem Statement:** {settings.SIH_PROBLEM_ID}

---
> ⚠️ **{settings.DATASET_DISCLAIMER}**
---

### API Sections
- **Authentication**: JWT-based login
- **Users**: RBAC management (ADMIN only)
- **Projects**: Land acquisition project registry
- **Predictions**: Live ML inference — delay risk, risk score, predicted delay days
- **Risk Factors**: Shapley-consistent attributions per prediction
- **Interventions**: Officer-assigned action tracking
- **Field Updates**: Mobile field update ingestion with offline sync
- **Alerts**: Severity-tiered alert management
- **GIS**: GeoJSON map overlays (synthetic coordinates)
- **Analytics**: Executive KPI dashboard, trends, model monitoring
- **Audit Logs**: Immutable event history
- **Model Monitoring**: Model registry and lifecycle promotion
""",
    version=settings.VERSION,
    contact={"name": "BhoomiDrishti Team", "email": "team@bhoomidrishti.gov.in"},
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Global exception handler
# ---------------------------------------------------------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception on {request.url}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "request_id": str(request.headers.get("x-request-id", "N/A")),
            "detail": str(exc) if settings.DEBUG else "See server logs for details.",
        },
    )

# ---------------------------------------------------------------------------
# Include routes
# ---------------------------------------------------------------------------
app.include_router(api_router, prefix=settings.API_V1_PREFIX)

# ---------------------------------------------------------------------------
# Root and health
# ---------------------------------------------------------------------------
@app.get("/", tags=["Health"], summary="API root")
def root():
    return {
        "project": settings.PROJECT_NAME,
        "sih_id": settings.SIH_PROBLEM_ID,
        "version": settings.VERSION,
        "docs": "/docs",
        "health": "/health",
        "disclaimer": settings.DATASET_DISCLAIMER,
    }
         

@app.get("/health", tags=["Health"], summary="System health check")
def health():
    engine = MLEngine.get()
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "environment": settings.ENVIRONMENT,
        "ml_engine": engine.status,
    }
