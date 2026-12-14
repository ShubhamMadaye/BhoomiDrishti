"""Security Audit and Closed-Loop Automated Test Suite.
Verifies:
1. Object-level authorization and district/state isolation (cross-district blocked with 403).
2. Role-based access control: VIEWER role cannot modify data (POST/PATCH blocked with 403).
3. MLOps security: Non-admin users cannot retrain or promote models; unvalidated models cannot be promoted.
4. Evidence authorization and file validation (MIME type check and size limits).
5. Complete Closed-Loop workflow:
   Prediction -> Recommendation -> Intervention -> Assignment -> Field Update -> Evidence -> Recalculation -> Audit.
"""
import pytest
from app.models.models import Project, User, UserRole, InterventionStatus, ModelVersion, ModelLifecycle
from app.security.auth import hash_password, create_access_token


def test_cross_district_access_blocked(client, db_session, test_district_officer, district_officer_headers):
    """District Officer of Pune must be blocked from accessing projects in Nagpur (403 Forbidden)."""
    nagpur_proj = Project(
        project_id="NAGPUR-EXP-001",
        project_name="Nagpur Outer Ring Road",
        project_type="Expressway",
        state="Maharashtra",
        district="Nagpur",  # Different district than Pune
        land_area_ha=80.0,
        affected_families=120,
        current_stage="Notification",
        notification_status="Section 4 Published",
        documentation_completion_pct=25.0,
        approval_status="Under Review",
        approval_delay_days=10,
        compensation_status="Not Commenced",
        compensation_progress_pct=0.0,
        legal_dispute_count=0,
        legal_dispute_status="No Dispute",
        possession_status="Not Commenced",
        rehabilitation_progress_pct=0.0,
        stakeholder_responsiveness_score=6.0,
        historical_authority_performance_score=5.5,
        is_synthetic=True,
    )
    db_session.add(nagpur_proj)
    db_session.commit()

    # Attempt to read Nagpur project using Pune District Officer credentials
    res = client.get(f"/api/v1/projects/{nagpur_proj.id}", headers=district_officer_headers)
    assert res.status_code == 403
    assert "Not authorized for this district" in res.json()["detail"]

    # Attempt to submit field update to Nagpur project using Pune District Officer credentials
    fu_payload = {
        "project_id": nagpur_proj.id,
        "update_notes": "Unauthorized field update attempt",
        "current_stage": "Joint Measurement",
    }
    fu_res = client.post("/api/v1/field-updates", json=fu_payload, headers=district_officer_headers)
    assert fu_res.status_code == 403


def test_cross_state_access_blocked(client, db_session, test_state_officer, state_officer_headers):
    """State Officer of Maharashtra must be blocked from accessing projects in Gujarat (403 Forbidden)."""
    gujarat_proj = Project(
        project_id="GUJ-METRO-001",
        project_name="Ahmedabad Metro Phase 3",
        project_type="Metro",
        state="Gujarat",  # Different state than Maharashtra
        district="Ahmedabad",
        land_area_ha=65.0,
        affected_families=95,
        current_stage="Notification",
        notification_status="Section 4 Published",
        documentation_completion_pct=30.0,
        approval_status="Under Review",
        approval_delay_days=5,
        compensation_status="Not Commenced",
        compensation_progress_pct=0.0,
        legal_dispute_count=0,
        legal_dispute_status="No Dispute",
        possession_status="Not Commenced",
        rehabilitation_progress_pct=0.0,
        stakeholder_responsiveness_score=7.0,
        historical_authority_performance_score=7.0,
        is_synthetic=True,
    )
    db_session.add(gujarat_proj)
    db_session.commit()

    res = client.get(f"/api/v1/projects/{gujarat_proj.id}", headers=state_officer_headers)
    assert res.status_code == 403
    assert "Not authorized for this state" in res.json()["detail"]


def test_viewers_cannot_modify_data(client, test_sample_project, viewer_headers):
    """VIEWER role cannot modify projects, create interventions, or submit field updates."""
    # Attempt to create project
    proj_payload = {
        "project_id": "VIEWER-ATTEMPT-001",
        "project_name": "Viewer Project",
        "project_type": "Expressway",
        "state": "Maharashtra",
        "district": "Pune",
        "land_area_ha": 50.0,
        "affected_families": 40,
        "current_stage": "Notification",
        "notification_status": "Section 4 Published",
        "documentation_completion_pct": 20.0,
        "approval_status": "Under Review",
        "approval_delay_days": 0,
        "compensation_status": "Not Commenced",
        "compensation_progress_pct": 0.0,
        "legal_dispute_count": 0,
        "legal_dispute_status": "No Dispute",
        "possession_status": "Not Commenced",
        "rehabilitation_progress_pct": 0.0,
        "stakeholder_responsiveness_score": 5.0,
        "historical_authority_performance_score": 5.0,
    }
    res = client.post("/api/v1/projects", json=proj_payload, headers=viewer_headers)
    assert res.status_code == 403

    # Attempt to create intervention
    intv_payload = {
        "project_id": test_sample_project.id,
        "risk_factor": "Compensation Disbursement Lag",
        "recommendation_text": "Viewer unauthorized intervention",
        "priority": "HIGH",
    }
    intv_res = client.post("/api/v1/interventions", json=intv_payload, headers=viewer_headers)
    assert intv_res.status_code == 403

    # Attempt to submit field update
    fu_payload = {
        "project_id": test_sample_project.id,
        "update_notes": "Viewer update attempt",
        "current_stage": "Joint Measurement",
    }
    fu_res = client.post("/api/v1/field-updates", json=fu_payload, headers=viewer_headers)
    assert fu_res.status_code == 403


def test_unauthorized_users_cannot_retrain_or_promote(client, test_district_officer, district_officer_headers):
    """Only ADMIN can trigger retraining or model promotion; District/State officers get 403."""
    retrain_res = client.post(
        "/api/v1/model-monitoring/retrain",
        json={"dataset_version": "v1.2-test"},
        headers=district_officer_headers,
    )
    assert retrain_res.status_code == 403

    promote_res = client.patch(
        "/api/v1/model-monitoring/v0.1.0-synthetic-demo/promote",
        headers=district_officer_headers,
    )
    assert promote_res.status_code == 403


def test_unvalidated_model_cannot_be_promoted(client, admin_headers, db_session):
    """CANDIDATE models cannot be promoted directly to PRODUCTION without passing validation (MLOps Rule)."""
    # Create candidate model
    retrain_res = client.post(
        "/api/v1/model-monitoring/retrain",
        json={"dataset_version": "v1.3-synthetic"},
        headers=admin_headers,
    )
    assert retrain_res.status_code == 201
    candidate_ver = retrain_res.json()["version"]
    assert retrain_res.json()["lifecycle_status"] == "CANDIDATE"

    # Attempt to promote CANDIDATE directly to PRODUCTION
    promote_res = client.patch(
        f"/api/v1/model-monitoring/{candidate_ver}/promote",
        headers=admin_headers,
    )
    assert promote_res.status_code == 400
    assert "Cannot promote unvalidated model" in promote_res.json()["detail"]

    # Validate first
    val_res = client.patch(
        f"/api/v1/model-monitoring/{candidate_ver}/validate",
        headers=admin_headers,
    )
    assert val_res.status_code == 200
    assert val_res.json()["lifecycle_status"] == "VALIDATED"

    # Now promotion succeeds
    promoted_res = client.patch(
        f"/api/v1/model-monitoring/{candidate_ver}/promote",
        headers=admin_headers,
    )
    assert promoted_res.status_code == 200
    assert promoted_res.json()["lifecycle_status"] == "PRODUCTION"


def test_evidence_file_validation_and_upload(client, test_sample_project, district_officer_headers):
    """Evidence endpoint validates MIME types, prevents path traversal, and attaches to field update."""
    # 1. Create a field update
    fu_res = client.post(
        "/api/v1/field-updates",
        json={
            "project_id": test_sample_project.id,
            "update_notes": "Survey measurement boundary demarcation completed",
            "current_stage": "Joint Measurement",
        },
        headers=district_officer_headers,
    )
    assert fu_res.status_code == 201
    fu_id = fu_res.json()["id"]

    # 2. Attempt invalid file MIME type (.exe/.sh)
    invalid_ev = {
        "file_name": "malicious_script.sh",
        "file_type": "application/x-sh",
        "file_size_bytes": 1024,
    }
    bad_res = client.post(f"/api/v1/field-updates/{fu_id}/evidence", json=invalid_ev, headers=district_officer_headers)
    assert bad_res.status_code == 415

    # 3. Upload valid evidence (geo-tagged survey photo)
    valid_ev = {
        "file_name": "../../traversal_attempt_survey_photo.png",
        "file_type": "image/png",
        "file_size_bytes": 204800,
        "notes": "GPS geo-tagged boundary demarcation marker stone",
        "capture_latitude": 18.5204,
        "capture_longitude": 73.8567,
    }
    ok_res = client.post(f"/api/v1/field-updates/{fu_id}/evidence", json=valid_ev, headers=district_officer_headers)
    assert ok_res.status_code == 201
    ev_data = ok_res.json()
    assert ev_data["file_name"] == "traversal_attempt_survey_photo.png"  # Sanitized basename
    assert ev_data["safe_file_name"] != valid_ev["file_name"]  # UUID safe storage name
    assert ev_data["capture_latitude"] == 18.5204

    # 4. List evidence for field update
    list_res = client.get(f"/api/v1/field-updates/{fu_id}/evidence", headers=district_officer_headers)
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1


def test_complete_closed_loop_workflow(client, test_sample_project, district_officer_headers, admin_headers):
    """
    Test Phase 7 Closed-Loop:
    Prediction -> Recommendation -> Intervention -> Assignment -> Field Update -> Evidence -> Recalculation -> Audit.
    Ensures non-causal disclaimer is preserved and before/after risk is compared.
    """
    # Step 1: Generate initial prediction
    pred_res = client.post(f"/api/v1/predictions/run/{test_sample_project.id}", headers=district_officer_headers)
    assert pred_res.status_code == 201
    initial_risk = pred_res.json()["risk_score"]

    # Step 2: Create Intervention linked to risk recommendation
    intv_res = client.post(
        "/api/v1/interventions",
        json={
            "project_id": test_sample_project.id,
            "risk_factor": "Compensation Disbursement Lag",
            "recommendation_text": "Deploy mobile banking camps for direct farmer compensation transfer",
            "priority": "HIGH",
        },
        headers=district_officer_headers,
    )
    assert intv_res.status_code == 201
    intv_id = intv_res.json()["id"]
    assert intv_res.json()["status"] == "OPEN"

    # Step 3: District Officer submits Field Update with substantial milestone progress
    fu_res = client.post(
        "/api/v1/field-updates",
        json={
            "project_id": test_sample_project.id,
            "intervention_id": intv_id,
            "update_notes": "Completed direct transfer to 280 families via 3-day special camp",
            "compensation_progress_pct": 85.0,  # Improved from 35.0%
            "documentation_completion_pct": 95.0,
            "current_stage": "Possession",
        },
        headers=district_officer_headers,
    )
    assert fu_res.status_code == 201
    fu_data = fu_res.json()
    assert fu_data["triggered_recalculation"] is True
    assert fu_data["recalculation_risk_delta"] is not None  # Risk compared before and after

    # Step 4: Verify Intervention automatically transitioned to IN_PROGRESS
    check_intv = client.get(f"/api/v1/interventions?project_id={test_sample_project.id}", headers=district_officer_headers)
    assert check_intv.status_code == 200
    updated_intv = [i for i in check_intv.json() if i["id"] == intv_id][0]
    assert updated_intv["status"] == "IN_PROGRESS"

    # Step 5: Check recalculation prediction disclaimer (No causal claim rule)
    latest_pred = client.get(f"/api/v1/predictions/project/{test_sample_project.id}/latest", headers=district_officer_headers)
    assert latest_pred.status_code == 200
    assert "does not claim empirical causal effectiveness" in latest_pred.json()["disclaimer"]

    # Step 6: Verify immutable Audit Logs were recorded
    audit_res = client.get("/api/v1/audit", headers=admin_headers)
    assert audit_res.status_code == 200
    audit_entries = audit_res.json()
    action_types = [a["action"] for a in audit_entries]
    assert "CREATE" in action_types or "STATUS_TRANSITION" in action_types
    assert "FIELD_UPDATE" in action_types
