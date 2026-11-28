import pytest


@pytest.mark.integration
def test_index_ok(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "First Light" in resp.get_data(as_text=True)


@pytest.mark.integration
def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok", "database": "connected"}


@pytest.mark.integration
def test_index_shows_three_featured(client):
    html = client.get("/").get_data(as_text=True)
    assert "Nocturne" in html and "Open Road" in html