import pytest

from tests.conftest import query


@pytest.mark.integration
def test_anonymous_can_add_to_cart(client):
    resp = client.post("/cart/add/1", data={"quantity": "2"},
                       follow_redirects=True)
    assert resp.status_code == 200
    with client.session_transaction() as s:
        assert s["cart"]["1"] == 2


@pytest.mark.integration
def test_cart_add_over_stock_rejected(client):
    client.post("/cart/add/1", data={"quantity": "999"}, follow_redirects=True)
    with client.session_transaction() as s:
        assert not s.get("cart")


@pytest.mark.integration
def test_cart_remove(client):
    client.post("/cart/add/1", data={"quantity": "1"})
    client.post("/cart/remove/1", follow_redirects=True)
    with client.session_transaction() as s:
        assert "1" not in s.get("cart", {})


@pytest.mark.integration
def test_wishlist_requires_login(client):
    assert client.get("/wishlist").status_code == 302


@pytest.mark.integration
def test_wishlist_toggle_adds_and_removes(customer_client, app):
    customer_client.post("/wishlist/toggle/2", follow_redirects=True)
    assert query(app, "SELECT COUNT(*) FROM wishlist_items WHERE product_id=2") == 1
    customer_client.post("/wishlist/toggle/2", follow_redirects=True)
    assert query(app, "SELECT COUNT(*) FROM wishlist_items WHERE product_id=2") == 0


@pytest.mark.integration
def test_checkout_creates_order(customer_client, app):
    customer_client.post("/cart/add/1", data={"quantity": "1"})
    resp = customer_client.post("/checkout", data={
        "customer_name": "Покупатель",
        "customer_phone": "+70000000001",
        "customer_email": "",
    }, follow_redirects=True)
    assert resp.status_code == 200
    assert query(app, "SELECT COUNT(*) FROM orders") == 1
    assert query(app, "SELECT COUNT(*) FROM order_items") == 1


@pytest.mark.integration
def test_checkout_empty_cart_redirects(customer_client):
    resp = customer_client.post("/checkout", follow_redirects=False)
    assert resp.status_code in (301, 302)