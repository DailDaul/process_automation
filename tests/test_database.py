from app.database import _prepare_schema_sql, _schema_object_names


def test_roles_insert_removed():
    sql = "INSERT INTO roles(role_id) VALUES (1);\nCREATE TABLE t(id INT);"
    out = _prepare_schema_sql(sql)
    assert "INSERT INTO roles" not in out
    assert "IF NOT EXISTS t" in out


def test_create_view_if_not_exists():
    out = _prepare_schema_sql("CREATE VIEW v AS SELECT 1;")
    assert "CREATE VIEW IF NOT EXISTS v" in out


def test_schema_object_names_parsing():
    sql = (
        "CREATE VIEW IF NOT EXISTS v1 AS SELECT 1;\n"
        "CREATE VIEW v2 AS SELECT 2;\n"
        "CREATE TRIGGER trg BEFORE INSERT ON x BEGIN SELECT 1; END;"
    )
    assert _schema_object_names(sql, "VIEW") == ["v1", "v2"]
    assert _schema_object_names(sql, "TRIGGER") == ["trg"]