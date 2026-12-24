from pathlib import Path

from fastapi.testclient import TestClient

from notes_api.core.config import settings
from notes_api.main import app


def test_create_and_list_notes(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(settings, "data_dir", tmp_path)
    client = TestClient(app)

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}

    created = client.post("/notes", json={"title": "Lab 1", "body": "Dockerfile"})
    assert created.status_code == 201
    assert created.json()["title"] == "Lab 1"

    listed = client.get("/notes")
    assert listed.status_code == 200
    assert len(listed.json()) == 1
