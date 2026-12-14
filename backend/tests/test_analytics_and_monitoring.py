import pytest
from app.models.models import ModelVersion, ModelLifecycle


def test_kpi_summary(client, admin_headers, test_sample_project):
    # Run prediction
    client.post(f"/api/v1/predictions/run/{test_sample_project.id}", headers=admin_headers)

    response = client.get("/api/v1/analytics/kpi", headers=admin_headers)
    assert response.status_code == 200
    kpi = response.json()
    assert kpi["total_projects"] >= 1
    assert "avg_risk_score" in kpi
    assert "disclaimer" in kpi


def test_model_status_and_global_drivers(client, admin_headers):
    # Model status
    status_resp = client.get("/api/v1/analytics/model-status", headers=admin_headers)
    assert status_resp.status_code == 200
    status_data = status_resp.json()
    assert status_data["loaded"] is True
    assert status_data["features_count"] > 0

    # Global drivers
    drivers_resp = client.get("/api/v1/analytics/global-drivers", headers=admin_headers)
    assert drivers_resp.status_code == 200
    drivers_data = drivers_resp.json()
    assert "drivers" in drivers_data
    assert len(drivers_data["drivers"]) > 0


def test_audit_logs_query(client, admin_headers, test_sample_project):
    response = client.get("/api/v1/audit", headers=admin_headers)
    assert response.status_code == 200
    logs = response.json()
    assert isinstance(logs, list)


def test_model_registry_and_promotion(client, admin_headers, db_session):
    # Seed a validated model candidate
    candidate = ModelVersion(
        version="v0.2.0-candidate-test",
        dataset_version="v1.0-synthetic-demo",
        lifecycle_status=ModelLifecycle.VALIDATED,
        primary_task="Delay Classification & Regression",
        test_accuracy=0.88,
        test_roc_auc=0.91,
        test_f1=0.86,
    )
    db_session.add(candidate)
    db_session.commit()

    # List versions
    list_resp = client.get("/api/v1/model-monitoring", headers=admin_headers)
    assert list_resp.status_code == 200
    versions = list_resp.json()
    assert any(v["version"] == "v0.2.0-candidate-test" for v in versions)

    # Promote to production
    promote_resp = client.patch(
        "/api/v1/model-monitoring/v0.2.0-candidate-test/promote",
        headers=admin_headers,
    )
    assert promote_resp.status_code == 200
    assert promote_resp.json()["lifecycle_status"] == "PRODUCTION"
