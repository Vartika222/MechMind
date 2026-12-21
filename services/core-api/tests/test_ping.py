from fastapi.testclient import TestClient

from app.main import app


def test_ping_ok() -> None:
    resp = TestClient(app).get("/v1/ping")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_database_url_gets_psycopg_driver() -> None:
    from app.config import Settings

    s = Settings(database_url="postgresql://u:p@db:5432/mechmind")
    assert s.sqlalchemy_url == "postgresql+psycopg://u:p@db:5432/mechmind"
