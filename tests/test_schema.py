import pytest
from sqlalchemy.exc import IntegrityError

from tests.conftest import query


def _raw(app, sql):
    from app.database import get_db
    from sqlalchemy import text
    with app.app_context():
        return get_db().execute(text(sql))


@pytest.mark.integration
def test_seed_data_present(app):
    assert query(app, "SELECT COUNT(*) FROM roles") == 2
    assert query(app, "SELECT COUNT(*) FROM media_types") == 4
    assert query(app, "SELECT COUNT(*) FROM products") == 3


@pytest.mark.integration
def test_duplicate_phone_rejected(app):
    with pytest.raises(IntegrityError):
        _raw(app,
             "INSERT INTO users(role_id,username,login,phone,password_hash) "
             "VALUES(1,'A','a1','+70000000000','x')")
        _raw(app,
             "INSERT INTO users(role_id,username,login,phone,password_hash) "
             "VALUES(1,'B','b1','+70000000000','x')")


@pytest.mark.integration
def test_price_overlap_trigger(app):
    with pytest.raises(IntegrityError):
        _raw(app,
             "INSERT INTO product_prices(product_id,retail_price,valid_from) "
             "VALUES(1,1000,'2026-06-01')")


@pytest.mark.integration
def test_inventory_no_update(app):
    with pytest.raises(IntegrityError):
        _raw(app, "UPDATE inventory_movements SET quantity=1")