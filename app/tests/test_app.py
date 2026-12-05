"""Integration tests against a real PostgreSQL (DATABASE_URL must point at a throwaway DB)."""
import os

import pytest

from notes import create_app
from notes.db import get_db, init_db

pytestmark = pytest.mark.skipif(
    not os.environ.get("DATABASE_URL"), reason="DATABASE_URL not set"
)


@pytest.fixture
def app():
    app = create_app({"TESTING": True})
    with app.app_context():
        init_db()
        get_db().execute("TRUNCATE notes")
        get_db().commit()
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


def test_healthz(client):
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok", "database": "ok"}


def test_create_and_list_note(client):
    resp = client.post("/notes", data={"content": "hello"})
    assert resp.status_code == 303
    assert client.get("/api/notes").get_json()[0]["content"] == "hello"


def test_rejects_empty_note(client):
    assert client.post("/notes", data={"content": "   "}).status_code == 400
    assert client.get("/api/notes").get_json() == []


def test_rejects_overlong_note(client):
    assert client.post("/notes", data={"content": "x" * 501}).status_code == 400


def test_html_is_escaped(client):
    client.post("/notes", data={"content": "<script>alert(1)</script>"})
    body = client.get("/").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in body
    assert "&lt;script&gt;" in body


def test_missing_database_url_fails_fast(monkeypatch):
    monkeypatch.delenv("DATABASE_URL")
    with pytest.raises(RuntimeError):
        create_app()
