import pytest


def test_create_and_update_intervention(client, admin_headers, test_sample_project):
    # 1. Create intervention
    create_resp = client.post(
        "/api/v1/interventions",
        headers=admin_headers,
        json={
            "project_id": test_sample_project.id,
            "risk_factor": "Compensation Disbursement Lag",
            "recommendation_text": "Expedite RTGS direct bank transfer to 120 verified landholders.",
            "priority": "HIGH",
            "notes": "Pending bank KYC checks.",
        },
    )
    assert create_resp.status_code == 201
    intervention = create_resp.json()
    assert intervention["status"] == "OPEN"
    int_id = intervention["id"]

    # 2. Update status to IN_PROGRESS
    patch_resp = client.patch(
        f"/api/v1/interventions/{int_id}",
        headers=admin_headers,
        json={"status": "IN_PROGRESS", "notes": "Disbursement list submitted to treasury."},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "IN_PROGRESS"


def test_field_update_triggers_recalculation(client, district_officer_headers, test_sample_project):
    # Initial prediction to establish baseline
    client.post(f"/api/v1/predictions/run/{test_sample_project.id}", headers=district_officer_headers)

    # Submit field update with significant progress
    resp = client.post(
        "/api/v1/field-updates",
        headers=district_officer_headers,
        json={
            "project_id": test_sample_project.id,
            "update_notes": "Completed direct compensation disbursement for 85% of affected families.",
            "compensation_progress_pct": 85.0,
            "documentation_completion_pct": 90.0,
            "current_stage": "Possession",
            "submission_latitude": 18.5204,
            "submission_longitude": 73.8567,
            "is_offline_sync": False,
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["triggered_recalculation"] is True
    assert data["project_id"] == test_sample_project.id


def test_field_update_idempotency(client, district_officer_headers, test_sample_project):
    key = "idem-key-test-uuid-001"
    payload = {
        "project_id": test_sample_project.id,
        "update_notes": "Synced offline survey report",
        "documentation_completion_pct": 75.0,
        "is_offline_sync": True,
        "local_idempotency_key": key,
    }

    # First post
    resp1 = client.post("/api/v1/field-updates", headers=district_officer_headers, json=payload)
    assert resp1.status_code == 201
    id1 = resp1.json()["id"]

    # Duplicate post with same idempotency key
    resp2 = client.post("/api/v1/field-updates", headers=district_officer_headers, json=payload)
    assert resp2.status_code == 201
    assert resp2.json()["id"] == id1
