from fastapi import APIRouter
from app.api.v1 import health, auth, users, projects, predictions, interventions, field_updates, alerts, gis, analytics, audit, model_monitoring

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(projects.router)
api_router.include_router(predictions.router)
api_router.include_router(interventions.router)
api_router.include_router(field_updates.router)
api_router.include_router(alerts.router)
api_router.include_router(gis.router)
api_router.include_router(analytics.router)
api_router.include_router(audit.router)
api_router.include_router(model_monitoring.router)
