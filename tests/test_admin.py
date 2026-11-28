import pytest

from tests.conftest import query, register, login


@pytest.mark.integration
def test_admin_forbidden_for_customer(customer_client):
    resp = customer_client.get("/employee/products", follow_redirects=True)
    assert resp.status_code == 200
    assert "сотрудник" in resp.get_data(as_text=True).lower()


@pytest.mark.integration
def test_admin_anonymous_redirect(client):
    assert client.get("/employee/products").status_code in (301, 302)


@pytest.mark.integration
def test_admin_dashboard_ok(employee_client):
    assert employee_client.get("/employee/").status_code == 200


@pytest.mark.integration
def test_admin_products_list(employee_client):
    resp = employee_client.get("/employee/products")
    assert resp.status_code == 200
    assert "First Light" in resp.get_data(as_text=True)


@pytest.mark.integration
def test_admin_product_create(employee_client, app):
    resp = employee_client.post("/employee/products/new", data={
        "title": "Новый альбом",
        "catalog_number": "NEW-001",
        "media_type_id": "1",
        "manufacturer_company_id": "1",
        "release_date": "2026-01-01",
        "description": "Тест",
        "price": "1499,00",
        "stock": "5",
    }, follow_redirects=False)
    assert resp.status_code in (200, 302)
    assert query(
        app, "SELECT COUNT(*) FROM products WHERE catalog_number='NEW-001'"
    ) == 1


@pytest.mark.integration
def test_admin_product_create_invalid_price(employee_client, app):
    employee_client.post("/employee/products/new", data={
        "title": "Плохой", "catalog_number": "BAD-1",
        "media_type_id": "1", "manufacturer_company_id": "1",
        "price": "abc", "stock": "0",
    }, follow_redirects=False)
    assert query(
        app, "SELECT COUNT(*) FROM products WHERE catalog_number='BAD-1'"
    ) == 0


@pytest.mark.integration
def test_admin_product_edit(employee_client, app):
    employee_client.post("/employee/products/1/edit", data={
        "title": "First Light (Deluxe)",
        "catalog_number": "MU-CD-001",
        "description": "обновлено",
        "release_date": "2023-05-01",
        "price": "1599,00",
    }, follow_redirects=False)
    title = query(app, "SELECT title FROM products WHERE product_id=1")
    assert title == "First Light (Deluxe)"


@pytest.mark.integration
def test_admin_statistics(employee_client):
    resp = employee_client.get("/employee/statistics")
    assert resp.status_code == 200


@pytest.mark.integration
def test_admin_ensemble_create(employee_client, app):
    employee_client.post("/employee/ensembles/new", data={
        "name": "Новый Ансамбль",
        "ensemble_type": "Рок-группа",
        "description": "",
        "founded_year": "2000",
        "disbanded_year": "",
    }, follow_redirects=False)
    assert query(
        app, "SELECT COUNT(*) FROM ensembles WHERE name='Новый Ансамбль'"
    ) == 1