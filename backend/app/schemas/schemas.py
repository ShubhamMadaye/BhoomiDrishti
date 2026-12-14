"""Pydantic schemas for all API request/response models."""
from __future__ import annotations
from datetime import datetime
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, EmailStr, Field, field_validator


# ============================================================
# Auth
# ============================================================
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    role: str
    full_name: str


# ============================================================
# User
# ============================================================
class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    role: str = "VIEWER"
    state_scope: Optional[str] = None
    district_scope: Optional[str] = None


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    state_scope: Optional[str]
    district_scope: Optional[str]
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ============================================================
# Project
# ============================================================
class ProjectCreate(BaseModel):
    project_id: str
    project_name: str
    project_type: str
    state: str
    district: str
    land_area_ha: float = Field(gt=0)
    affected_families: int = Field(gt=0)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    current_stage: str = "Notification"
    notification_status: Optional[str] = None
    documentation_completion_pct: float = Field(default=0.0, ge=0, le=100)
    approval_status: Optional[str] = None
    approval_delay_days: int = Field(default=0, ge=0)
    compensation_status: Optional[str] = None
    compensation_progress_pct: float = Field(default=0.0, ge=0, le=100)
    legal_dispute_count: int = Field(default=0, ge=0)
    legal_dispute_status: str = "No Active Dispute"
    possession_status: Optional[str] = None
    rehabilitation_progress_pct: float = Field(default=0.0, ge=0, le=100)
    stakeholder_responsiveness_score: float = Field(default=5.0, ge=0, le=10)
    historical_authority_performance_score: float = Field(default=5.0, ge=0, le=10)
    project_start_date: Optional[str] = None
    planned_completion_date: Optional[str] = None


class ProjectUpdate(BaseModel):
    project_name: Optional[str] = None
    current_stage: Optional[str] = None
    documentation_completion_pct: Optional[float] = None
    approval_delay_days: Optional[int] = None
    compensation_progress_pct: Optional[float] = None
    legal_dispute_count: Optional[int] = None
    legal_dispute_status: Optional[str] = None
    rehabilitation_progress_pct: Optional[float] = None
    possession_status: Optional[str] = None
    stakeholder_responsiveness_score: Optional[float] = None
    historical_authority_performance_score: Optional[float] = None


class ProjectOut(BaseModel):
    id: int
    project_id: str
    project_name: str
    project_type: str
    state: str
    district: str
    land_area_ha: float
    affected_families: int
    latitude: Optional[float]
    longitude: Optional[float]
    current_stage: str
    documentation_completion_pct: float
    approval_delay_days: int
    compensation_progress_pct: float
    legal_dispute_count: int
    legal_dispute_status: str
    rehabilitation_progress_pct: float
    stakeholder_responsiveness_score: float
    historical_authority_performance_score: float
    is_synthetic: bool
    data_completeness_pct: float
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectListOut(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[ProjectOut]


# ============================================================
# Prediction
# ============================================================
class PredictionRequest(BaseModel):
    """Triggers a live ML inference for the given project (by database id)."""
    project_db_id: int


class RiskFactorOut(BaseModel):
    feature: str
    display_name: str
    attribution_score: float
    direction: str
    explanation: str
    rank: int


class RecommendationOut(BaseModel):
    risk_driver: str
    recommendation_text: str
    priority: str
    responsible_role: Optional[str] = None


class PredictionOut(BaseModel):
    id: int
    project_id: int
    delay_probability: float
    risk_score: float
    risk_category: str
    predicted_delay_days: Optional[float]
    model_version: str
    model_artifact_hash: Optional[str]
    is_synthetic_evaluation: bool
    disclaimer: Optional[str]
    risk_factors: List[RiskFactorOut] = []
    recommendations: List[RecommendationOut] = []
    created_at: datetime

    model_config = {"from_attributes": True}


# ============================================================
# Intervention
# ============================================================
class InterventionCreate(BaseModel):
    project_id: int
    risk_factor: str
    recommendation_text: str
    priority: str = "MEDIUM"
    assigned_officer_id: Optional[int] = None
    due_date: Optional[datetime] = None
    notes: Optional[str] = None


class InterventionUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None
    assigned_officer_id: Optional[int] = None
    due_date: Optional[datetime] = None


class InterventionOut(BaseModel):
    id: int
    project_id: int
    risk_factor: str
    recommendation_text: str
    priority: str
    status: str
    assigned_officer_id: Optional[int]
    due_date: Optional[datetime]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ============================================================
# Field Update
# ============================================================
class FieldUpdateCreate(BaseModel):
    project_id: int
    intervention_id: Optional[int] = None
    update_notes: str
    current_stage: Optional[str] = None
    documentation_completion_pct: Optional[float] = Field(default=None, ge=0, le=100)
    compensation_progress_pct: Optional[float] = Field(default=None, ge=0, le=100)
    rehabilitation_progress_pct: Optional[float] = Field(default=None, ge=0, le=100)
    approval_delay_days: Optional[int] = None
    legal_dispute_count: Optional[int] = None
    submission_latitude: Optional[float] = None
    submission_longitude: Optional[float] = None
    is_offline_sync: bool = False
    local_idempotency_key: Optional[str] = None


class FieldUpdateOut(BaseModel):
    id: int
    project_id: int
    intervention_id: Optional[int]
    submitted_by: int
    update_notes: str
    triggered_recalculation: bool
    recalculation_risk_delta: Optional[float]
    is_offline_sync: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ============================================================
# Evidence
# ============================================================
class EvidenceCreate(BaseModel):
    file_name: str
    file_type: str
    file_size_bytes: Optional[int] = None
    notes: Optional[str] = None
    capture_latitude: Optional[float] = None
    capture_longitude: Optional[float] = None


class EvidenceOut(BaseModel):
    id: int
    field_update_id: int
    file_name: str
    safe_file_name: str
    file_type: str
    file_size_bytes: Optional[int]
    notes: Optional[str]
    capture_latitude: Optional[float]
    capture_longitude: Optional[float]
    created_at: datetime

    model_config = {"from_attributes": True}


# ============================================================
# Alert
# ============================================================
class AlertOut(BaseModel):
    id: int
    project_id: int
    alert_type: str
    severity: str
    message: str
    is_acknowledged: bool
    acknowledged_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


# ============================================================
# Analytics
# ============================================================
class KPISummary(BaseModel):
    total_projects: int
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int
    unassessed_count: int
    avg_delay_probability: float
    avg_risk_score: float
    total_alerts: int
    unacknowledged_alerts: int
    disclaimer: str


class RiskDistributionItem(BaseModel):
    risk_category: str
    count: int
    pct: float


class TrendItem(BaseModel):
    month: str
    avg_risk_score: float
    prediction_count: int


class ModelStatusOut(BaseModel):
    loaded: bool
    model_version: str
    artifact_hash: Optional[str]
    features_count: int
    is_synthetic_evaluation: bool
    disclaimer: str


# ============================================================
# GIS
# ============================================================
class GISFeature(BaseModel):
    type: str = "Feature"
    geometry: Dict[str, Any]
    properties: Dict[str, Any]


class GISCollection(BaseModel):
    type: str = "FeatureCollection"
    features: List[GISFeature]
    metadata: Dict[str, Any] = {}


# ============================================================
# Audit
# ============================================================
class AuditLogOut(BaseModel):
    id: int
    user_id: Optional[int]
    action: str
    entity: str
    entity_id: Optional[str]
    old_value: Optional[dict] = None
    new_value: Optional[dict] = None
    meta_data: Optional[dict] = Field(default=None, alias="metadata")
    ip_address: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True, "populate_by_name": True}
