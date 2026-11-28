import pytest

from tests.conftest import register, login, query


@pytest.mark.integration
def test_register_success(client, app):
    register(client, login="ivan@test.ru", email="ivan@test.ru")
    assert query(app, "SELECT COUNT(*) FROM users WHERE login='ivan@test.ru'") == 1
    assert query(
        app,
        "SELECT COUNT(*) FROM wishlists w JOIN users u ON u.user_id=w.user_id "
        "WHERE u.login='ivan@test.ru'",
    ) == 1


@pytest.mark.integration
def test_register_short_password_rejected(client, app):
    client.post("/auth/register", data={
        "username": "A", "login": "short@test.ru",
        "phone": "+70000000099", "password": "123",
    }, follow_redirects=False)
    assert query(app, "SELECT COUNT(*) FROM users") == 0

@pytest.mark.integration
def test_register_short_login_rejected(client, app):
    """Логин короче 3 символов отклоняется валидацией формы."""
    client.post("/auth/register", data={
        "username": "D", "login": "ab",
        "phone": "+70000000014", "password": "secret123",
    }, follow_redirects=False)
    assert query(app, "SELECT COUNT(*) FROM users WHERE phone='+70000000014'") == 0


@pytest.mark.integration
def test_register_without_phone_rejected(client, app):
    """Без телефона пользователь не создаётся."""
    client.post("/auth/register", data={
        "username": "E", "login": "e@test.ru",
        "phone": "", "password": "secret123",
    }, follow_redirects=False)
    assert query(app, "SELECT COUNT(*) FROM users WHERE login='e@test.ru'") == 0


@pytest.mark.integration
def test_register_invalid_email_rejected(client, app):
    """Некорректный e-mail отклоняется валидацией формы."""
    client.post("/auth/register", data={
        "username": "C", "login": "c@test.ru",
        "phone": "+70000000012", "email": "not-an-email",
        "password": "secret123",
    }, follow_redirects=False)
    assert query(app, "SELECT COUNT(*) FROM users WHERE login='c@test.ru'") == 0


@pytest.mark.integration
def test_login_success_sets_session(client):
    register(client, login="l@test.ru", phone="+70000000012")
    login(client, "l@test.ru")
    with client.session_transaction() as s:
        assert s.get("user_id") is not None


@pytest.mark.integration
def test_login_by_phone(client, app):
    register(client, login="p@test.ru", phone="+79990001234")
    uid = query(app, "SELECT user_id FROM users WHERE login='p@test.ru'")
    client.post("/auth/login",
                data={"identity": "+79990001234", "password": "secret123"},
                follow_redirects=False)
    with client.session_transaction() as s:
        assert s.get("user_id") == uid


@pytest.mark.integration
def test_logout_clears_session(customer_client):
    customer_client.post("/auth/logout", follow_redirects=False)
    with customer_client.session_transaction() as s:
        assert s.get("user_id") is None