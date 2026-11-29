import os
import tempfile

import pytest
from sqlalchemy import text
from app.database import get_engine

from app import create_app
from app.database import get_db


@pytest.fixture()
def app():
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    application = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "DATABASE_URL": f"sqlite:///{db_path}",
    })
    
    # --- ВАЖНОЕ ИСПРАВЛЕНИЕ ---
    # Отключаем закрытие БД после каждого запроса в тестах
    application.teardown_appcontext_funcs.clear() 
    # --------------------------
    
    yield application
    
    from app import database
    database._engines.clear()
    try:
        os.remove(db_path)
    except OSError:
        pass

@pytest.fixture()
def client(app):
    return app.test_client()

def query(app, sql, params=None):
    """Выполнить SQL в контексте приложения и вернуть первую колонку первой строки."""
    with app.app_context():
        # Используем connect() для одноразового запроса
        with get_engine().connect() as conn:
            result = conn.execute(text(sql), params or {}).scalar_one()
            return result

def exec_sql(app, sql, params=None):
    with app.app_context():
        from app.database import get_engine
        from sqlalchemy import text
        with get_engine().begin() as conn:
            conn.execute(text(sql), params or {})

def register(client, *, login, password="secret123",
             username="Тест", phone="+70000000000", email=None):
    payload = {"username": username, "login": login, "phone": phone,
               "password": password}
    if email is not None:
        payload["email"] = email
    return client.post("/auth/register", data=payload, follow_redirects=False)


def login(client, identity, password="secret123"):
    return client.post("/auth/login",
                       data={"identity": identity, "password": password},
                       follow_redirects=False)


@pytest.fixture()
def customer_client(client):
    register(client, login="customer@test.ru", phone="+70000000001",
             email="customer@test.ru")
    login(client, "customer@test.ru")
    return client


@pytest.fixture()
def employee_client(client, app):
    register(client, login="employee@test.ru", phone="+70000000002",
             email="employee@test.ru")
    exec_sql(app, "UPDATE users SET role_id=2 WHERE login='employee@test.ru'")
    login(client, "employee@test.ru")
    return client
