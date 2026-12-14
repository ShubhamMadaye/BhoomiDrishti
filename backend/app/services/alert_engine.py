"""Alert engine — generates severity-tiered alerts based on risk thresholds and state changes."""
from datetime import datetime, timezone
from typing import List
from sqlalchemy.orm import Session
from app.models.models import Alert, AlertSeverity, Project, Prediction


def generate_risk_alerts(
    db: Session,
    project: Project,
    new_prediction: Prediction,
    previous_risk_score: float = None,
) -> List[Alert]:
    alerts_created = []
    now = datetime.now(timezone.utc)

    risk_score = new_prediction.risk_score
    risk_category = new_prediction.risk_category.value if hasattr(new_prediction.risk_category, 'value') else str(new_prediction.risk_category)

    # Alert 1: Newly crossed HIGH threshold
    if risk_score >= 70:
        alert = Alert(
            project_id=project.id,
            alert_type="HIGH_RISK_THRESHOLD",
            severity=AlertSeverity.HIGH,
            message=f"Project '{project.project_name}' has crossed the HIGH risk threshold with a risk score of {risk_score:.1f}/100.",
            created_at=now,
        )
        db.add(alert)
        alerts_created.append(alert)

    # Alert 2: Significant risk increase (>=10 points from previous)
    if previous_risk_score is not None and (risk_score - previous_risk_score) >= 10:
        delta = risk_score - previous_risk_score
        severity = AlertSeverity.CRITICAL if delta >= 20 else AlertSeverity.HIGH
        alert = Alert(
            project_id=project.id,
            alert_type="RISK_SPIKE",
            severity=severity,
            message=f"Risk score for '{project.project_name}' increased by {delta:.1f} points (from {previous_risk_score:.1f} to {risk_score:.1f}).",
            created_at=now,
        )
        db.add(alert)
        alerts_created.append(alert)

    # Alert 3: Active legal stay
    if project.legal_dispute_status == "Active Stay":
        alert = Alert(
            project_id=project.id,
            alert_type="LEGAL_STAY_ACTIVE",
            severity=AlertSeverity.CRITICAL,
            message=f"Project '{project.project_name}' has an active judicial stay order. Legal resolution is required before possession.",
            created_at=now,
        )
        db.add(alert)
        alerts_created.append(alert)

    db.flush()
    return alerts_created
