import pytest


def test_run_live_prediction(client, admin_headers, test_sample_project):
    response = client.post(
        f"/api/v1/predictions/run/{test_sample_project.id}",
        headers=admin_headers,
    )
    assert response.status_code == 201
    data = response.json()

    # Verify real ML inference fields
    assert "delay_probability" in data
    assert 0.0 <= data["delay_probability"] <= 1.0
    assert "risk_score" in data
    assert 0.0 <= data["risk_score"] <= 100.0
    assert data["risk_category"] in ["LOW", "MEDIUM", "HIGH"]
    assert "predicted_delay_days" in data
    assert data["predicted_delay_days"] >= 0.0

    # Model metadata and synthetic disclaimer adherence
    assert data["is_synthetic_evaluation"] is True
    assert "Synthetic" in data["disclaimer"] or "demonstration" in data["disclaimer"].lower()
    assert data["model_version"] is not None

    # SHAP Risk factors explainability
    assert len(data["risk_factors"]) > 0
    top_factor = data["risk_factors"][0]
    assert "feature" in top_factor
    assert "attribution_score" in top_factor
    assert "direction" in top_factor
    assert "explanation" in top_factor

    # Traceable recommendations
    assert len(data["recommendations"]) > 0
    assert "risk_driver" in data["recommendations"][0]
    assert "recommendation_text" in data["recommendations"][0]


def test_get_project_predictions(client, admin_headers, test_sample_project):
    # Run prediction first
    client.post(f"/api/v1/predictions/run/{test_sample_project.id}", headers=admin_headers)

    response = client.get(
        f"/api/v1/predictions/project/{test_sample_project.id}",
        headers=admin_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["project_id"] == test_sample_project.id
