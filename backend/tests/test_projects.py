import pytest


def test_create_project_admin(client, admin_headers):
    payload = {
        "project_id": "TEST-PRJ-2026-002",
        "project_name": "Metro Rail Phase 3 corridor",
        "project_type": "Metro Rail",
        "state": "Karnataka",
        "district": "Bengaluru Urban",
        "land_area_ha": 85.0,
        "affected_families": 150,
        "latitude": 12.9716,
        "longitude": 77.5946,
        "current_stage": "Joint Measurement",
        "documentation_completion_pct": 50.0,
        "approval_delay_days": 20,
        "compensation_progress_pct": 10.0,
        "legal_dispute_count": 0,
        "rehabilitation_progress_pct": 5.0,
    }
    response = client.post("/api/v1/projects", headers=admin_headers, json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["project_id"] == "TEST-PRJ-2026-002"
    assert data["state"] == "Karnataka"
    assert data["is_synthetic"] is True


def test_get_project_detail(client, admin_headers, test_sample_project):
    response = client.get(f"/api/v1/projects/{test_sample_project.id}", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["project_id"] == test_sample_project.project_id


def test_district_isolation_enforcement(client, district_officer_headers, admin_headers):
    # Create project in Gujarat
    payload = {
        "project_id": "TEST-PRJ-2026-GUJ",
        "project_name": "Ahmedabad Port Connectivity",
        "project_type": "Industrial Corridor",
        "state": "Gujarat",
        "district": "Ahmedabad",
        "land_area_ha": 200.0,
        "affected_families": 400,
    }
    create_resp = client.post("/api/v1/projects", headers=admin_headers, json=payload)
    assert create_resp.status_code == 201
    guj_id = create_resp.json()["id"]

    # Pune district officer trying to access Gujarat project must get 403
    response = client.get(f"/api/v1/projects/{guj_id}", headers=district_officer_headers)
    assert response.status_code == 403


def test_list_projects_pagination(client, admin_headers, test_sample_project):
    response = client.get("/api/v1/projects?page=1&page_size=10", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert data["total"] >= 1
    assert data["page"] == 1


def test_update_project(client, admin_headers, test_sample_project):
    response = client.patch(
        f"/api/v1/projects/{test_sample_project.id}",
        headers=admin_headers,
        json={"documentation_completion_pct": 85.0, "current_stage": "Possession"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["documentation_completion_pct"] == 85.0
    assert data["current_stage"] == "Possession"
