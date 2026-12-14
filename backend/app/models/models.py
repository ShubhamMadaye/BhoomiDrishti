import enum
from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Text, DateTime,
    ForeignKey, Enum as SAEnum, JSON
)
from sqlalchemy.orm import relationship, DeclarativeBase
from sqlalchemy import func


class Base(DeclarativeBase):
    pass


class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    STATE_OFFICER = "STATE_OFFICER"
    DISTRICT_OFFICER = "DISTRICT_OFFICER"
    VIEWER = "VIEWER"


class RiskCategory(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class InterventionStatus(str, enum.Enum):
    OPEN = "OPEN"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    VERIFIED = "VERIFIED"
    CLOSED = "CLOSED"


class AlertSeverity(str, enum.Enum):
    INFO = "INFO"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ModelLifecycle(str, enum.Enum):
    CANDIDATE = "CANDIDATE"
    VALIDATED = "VALIDATED"
    APPROVED = "APPROVED"
    PRODUCTION = "PRODUCTION"
    RETIRED = "RETIRED"


def utcnow():
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(SAEnum(UserRole), nullable=False, default=UserRole.VIEWER)
    state_scope = Column(String(100), nullable=True)
    district_scope = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    interventions = relationship("Intervention", back_populates="assigned_officer", foreign_keys="Intervention.assigned_officer_id")
    field_updates = relationship("FieldUpdate", back_populates="submitted_by_user")
    audit_logs = relationship("AuditLog", back_populates="user")


# ---------------------------------------------------------------------------
# Project
# ---------------------------------------------------------------------------
class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(String(50), unique=True, index=True, nullable=False)
    project_name = Column(String(255), nullable=False)
    project_type = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    district = Column(String(100), nullable=False)
    land_area_ha = Column(Float, nullable=False)
    affected_families = Column(Integer, nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    current_stage = Column(String(50), nullable=False, default="Notification")
    # Administrative
    notification_status = Column(String(100), nullable=True)
    documentation_completion_pct = Column(Float, default=0.0)
    approval_status = Column(String(100), nullable=True)
    approval_delay_days = Column(Integer, default=0)
    # Compensation
    compensation_status = Column(String(100), nullable=True)
    compensation_progress_pct = Column(Float, default=0.0)
    # Legal
    legal_dispute_count = Column(Integer, default=0)
    legal_dispute_status = Column(String(100), default="No Active Dispute")
    # Possession & R&R
    possession_status = Column(String(100), nullable=True)
    rehabilitation_progress_pct = Column(Float, default=0.0)
    # Operational scores
    stakeholder_responsiveness_score = Column(Float, default=5.0)
    historical_authority_performance_score = Column(Float, default=5.0)
    # Dates
    project_start_date = Column(String(20), nullable=True)
    planned_completion_date = Column(String(20), nullable=True)
    # Data provenance
    is_synthetic = Column(Boolean, default=True, nullable=False)
    dataset_version = Column(String(50), default="v1.0-synthetic-demo")
    data_completeness_pct = Column(Float, default=100.0)
    last_data_update = Column(DateTime(timezone=True), default=utcnow)

    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    predictions = relationship("Prediction", back_populates="project", cascade="all, delete-orphan")
    risk_factors = relationship("RiskFactor", back_populates="project", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="project", cascade="all, delete-orphan")
    interventions = relationship("Intervention", back_populates="project", cascade="all, delete-orphan")
    field_updates = relationship("FieldUpdate", back_populates="project", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="project", cascade="all, delete-orphan")


# ---------------------------------------------------------------------------
# Prediction
# ---------------------------------------------------------------------------
class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    model_version = Column(String(50), nullable=False)
    model_artifact_hash = Column(String(64), nullable=True)
    delay_probability = Column(Float, nullable=False)
    risk_score = Column(Float, nullable=False)  # 0-100
    risk_category = Column(SAEnum(RiskCategory), nullable=False)
    predicted_delay_days = Column(Float, nullable=True)
    data_completeness_pct = Column(Float, default=100.0)
    is_stale = Column(Boolean, default=False)
    is_synthetic_evaluation = Column(Boolean, default=True, nullable=False)
    disclaimer = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    project = relationship("Project", back_populates="predictions")
    stage_predictions = relationship("StagePrediction", back_populates="prediction", cascade="all, delete-orphan")


class StagePrediction(Base):
    __tablename__ = "stage_predictions"

    id = Column(Integer, primary_key=True, index=True)
    prediction_id = Column(Integer, ForeignKey("predictions.id"), nullable=False)
    stage_name = Column(String(50), nullable=False)
    stage_risk_score = Column(Float, nullable=True)
    stage_note = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    prediction = relationship("Prediction", back_populates="stage_predictions")


# ---------------------------------------------------------------------------
# Risk Factor (SHAP Explanation)
# ---------------------------------------------------------------------------
class RiskFactor(Base):
    __tablename__ = "risk_factors"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    prediction_id = Column(Integer, ForeignKey("predictions.id"), nullable=True)
    feature_name = Column(String(100), nullable=False)
    display_name = Column(String(200), nullable=False)
    attribution_score = Column(Float, nullable=False)
    direction = Column(String(20), nullable=False)  # INCREASING_RISK | REDUCING_RISK
    explanation = Column(Text, nullable=False)
    rank = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    project = relationship("Project", back_populates="risk_factors")


# ---------------------------------------------------------------------------
# Recommendation
# ---------------------------------------------------------------------------
class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    prediction_id = Column(Integer, ForeignKey("predictions.id"), nullable=True)
    risk_driver = Column(String(200), nullable=False)
    condition = Column(Text, nullable=False)
    recommendation_text = Column(Text, nullable=False)
    priority = Column(String(20), default="MEDIUM")  # HIGH, MEDIUM, LOW
    responsible_role = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    project = relationship("Project", back_populates="recommendations")


# ---------------------------------------------------------------------------
# Intervention
# ---------------------------------------------------------------------------
class Intervention(Base):
    __tablename__ = "interventions"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    recommendation_id = Column(Integer, ForeignKey("recommendations.id"), nullable=True)
    risk_factor = Column(String(200), nullable=False)
    recommendation_text = Column(Text, nullable=False)
    assigned_officer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    priority = Column(String(20), default="MEDIUM")
    status = Column(SAEnum(InterventionStatus), default=InterventionStatus.OPEN, nullable=False)
    due_date = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    project = relationship("Project", back_populates="interventions")
    assigned_officer = relationship("User", back_populates="interventions", foreign_keys=[assigned_officer_id])
    field_updates = relationship("FieldUpdate", back_populates="intervention")


# ---------------------------------------------------------------------------
# Field Update & Evidence
# ---------------------------------------------------------------------------
class FieldUpdate(Base):
    __tablename__ = "field_updates"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    intervention_id = Column(Integer, ForeignKey("interventions.id"), nullable=True)
    submitted_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    update_notes = Column(Text, nullable=False)
    current_stage = Column(String(50), nullable=True)
    documentation_completion_pct = Column(Float, nullable=True)
    compensation_progress_pct = Column(Float, nullable=True)
    rehabilitation_progress_pct = Column(Float, nullable=True)
    approval_delay_days = Column(Integer, nullable=True)
    legal_dispute_count = Column(Integer, nullable=True)
    submission_latitude = Column(Float, nullable=True)
    submission_longitude = Column(Float, nullable=True)
    triggered_recalculation = Column(Boolean, default=False)
    recalculation_risk_delta = Column(Float, nullable=True)
    is_offline_sync = Column(Boolean, default=False)
    local_idempotency_key = Column(String(100), nullable=True, unique=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    project = relationship("Project", back_populates="field_updates")
    intervention = relationship("Intervention", back_populates="field_updates")
    submitted_by_user = relationship("User", back_populates="field_updates", foreign_keys=[submitted_by])
    evidence = relationship("Evidence", back_populates="field_update", cascade="all, delete-orphan")


class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(Integer, primary_key=True, index=True)
    field_update_id = Column(Integer, ForeignKey("field_updates.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    safe_file_name = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)
    file_size_bytes = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)
    capture_latitude = Column(Float, nullable=True)
    capture_longitude = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    field_update = relationship("FieldUpdate", back_populates="evidence")


# ---------------------------------------------------------------------------
# Alert
# ---------------------------------------------------------------------------
class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    alert_type = Column(String(100), nullable=False)
    severity = Column(SAEnum(AlertSeverity), default=AlertSeverity.INFO, nullable=False)
    message = Column(Text, nullable=False)
    is_acknowledged = Column(Boolean, default=False)
    acknowledged_by = Column(Integer, nullable=True)
    acknowledged_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    project = relationship("Project", back_populates="alerts")


# ---------------------------------------------------------------------------
# Model Version Registry
# ---------------------------------------------------------------------------
class ModelVersion(Base):
    __tablename__ = "model_versions"

    id = Column(Integer, primary_key=True, index=True)
    version = Column(String(50), unique=True, nullable=False)
    dataset_version = Column(String(50), nullable=False)
    artifact_sha256 = Column(String(64), nullable=True)
    lifecycle_status = Column(SAEnum(ModelLifecycle), default=ModelLifecycle.CANDIDATE, nullable=False)
    primary_task = Column(String(100), nullable=True)
    features_count = Column(Integer, nullable=True)
    test_accuracy = Column(Float, nullable=True)
    test_precision = Column(Float, nullable=True)
    test_recall = Column(Float, nullable=True)
    test_f1 = Column(Float, nullable=True)
    test_roc_auc = Column(Float, nullable=True)
    test_pr_auc = Column(Float, nullable=True)
    test_brier_score = Column(Float, nullable=True)
    test_mae_days = Column(Float, nullable=True)
    test_rmse_days = Column(Float, nullable=True)
    test_r2 = Column(Float, nullable=True)
    is_synthetic_evaluation = Column(Boolean, default=True, nullable=False)
    disclaimer = Column(Text, nullable=True)
    prediction_count = Column(Integer, default=0)
    trained_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# ---------------------------------------------------------------------------
# Audit Log
# ---------------------------------------------------------------------------
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    entity = Column(String(100), nullable=False)
    entity_id = Column(String(50), nullable=True)
    old_value = Column(JSON, nullable=True)
    new_value = Column(JSON, nullable=True)
    meta_data = Column("metadata", JSON, nullable=True)
    ip_address = Column(String(45), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="audit_logs")
