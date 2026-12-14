import pytest


def test_alerts_lifecycle(client, admin_headers, test_sample_project):
    # Running prediction on a high risk / active legal stay project generates alerts
    client.post(f"/api/v1/predictions/run/{test_sample_project.id}", headers=admin_headers)

    # List alerts
    resp = client.get("/api/v1/alerts", headers=admin_headers)
    assert resp.status_code == 200
    alerts = resp.json()
    assert len(alerts) >= 1

    alert_id = alerts[0]["id"]
    assert alerts[0]["is_acknowledged"] is False

    # Acknowledge alert
    ack_resp = client.patch(f"/api/v1/alerts/{alert_id}/acknowledge", headers=admin_headers)
    assert ack_resp.status_code == 200
    assert ack_resp.json()["is_acknowledged"] is True


def test_gis_geojson_output(client, admin_headers, test_sample_project):
    response = client.get("/api/v1/gis/projects", headers=admin_headers)
    assert response.status_code == 200
    geojson = response.json()
    assert geojson["type"] == "FeatureCollection"
    assert "features" in geojson
    assert len(geojson["features"]) >= 1

    feat = geojson["features"][0]
    assert feat["type"] == "Feature"
    assert feat["geometry"]["type"] == "Point"
    assert "coordinates" in feat["geometry"]
    assert "coordinates_disclaimer" in feat["properties"]
    assert "DEMONSTRATION DATA" in feat["properties"]["coordinates_disclaimer"]
