import pytest


@pytest.mark.integration
def test_catalog_index_ok(client):
    assert client.get("/catalog/").status_code == 200


@pytest.mark.integration
def test_catalog_search_by_keyword(client):
    html = client.get("/catalog/?q=First").get_data(as_text=True)
    assert "First Light" in html


@pytest.mark.integration
def test_catalog_filter_by_media(client):
    html = client.get("/catalog/?media=1").get_data(as_text=True)
    assert "First Light" in html
    assert "MU-VIN-002" not in html  


@pytest.mark.integration
def test_product_detail_ok(client):
    resp = client.get("/catalog/1")
    assert resp.status_code == 200
    assert "First Light" in resp.get_data(as_text=True)


@pytest.mark.integration
def test_product_detail_404(client):
    assert client.get("/catalog/99999").status_code == 404