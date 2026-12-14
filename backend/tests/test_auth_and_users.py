import pytest


def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["project"] == "BhoomiDrishti"
    assert data["sih_id"] == "SIH26017"
    assert "disclaimer" in data


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "ml_engine" in data


def test_login_success(client, test_admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin_test@bhoomidrishti.gov.in", "password": "AdminSecurePass123!"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "ADMIN"
    assert data["user_id"] == test_admin_user.id


def test_login_invalid_password(client, test_admin_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin_test@bhoomidrishti.gov.in", "password": "WrongPassword!"},
    )
    assert response.status_code == 401


def test_get_current_user_me(client, admin_headers):
    response = client.get("/api/v1/auth/me", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "admin_test@bhoomidrishti.gov.in"
    assert data["role"] == "ADMIN"


def test_admin_create_user(client, admin_headers):
    response = client.post(
        "/api/v1/users",
        headers=admin_headers,
        json={
            "email": "district_nagpur@bhoomidrishti.gov.in",
            "full_name": "Nagpur District Officer",
            "password": "NagpurPass123!",
            "role": "DISTRICT_OFFICER",
            "state_scope": "Maharashtra",
            "district_scope": "Nagpur",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "district_nagpur@bhoomidrishti.gov.in"
    assert data["role"] == "DISTRICT_OFFICER"


def test_non_admin_cannot_create_user(client, district_officer_headers):
    response = client.post(
        "/api/v1/users",
        headers=district_officer_headers,
        json={
            "email": "hacker@test.com",
            "full_name": "Unauthorized User",
            "password": "HackerPass123!",
            "role": "ADMIN",
        },
    )
    assert response.status_code == 403
