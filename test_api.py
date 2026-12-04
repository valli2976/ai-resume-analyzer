from fastapi.testclient import TestClient

import database
from api import app


def test_api_analyze_and_history(tmp_path, monkeypatch):
    path = str(tmp_path / "test.db")
    monkeypatch.setattr("api.save_result", lambda r: database.save_result(r, path))
    monkeypatch.setattr("api.get_history", lambda: database.get_history(path=path))
    client = TestClient(app)

    body = {"resume_text": "Python and SQL", "job_description": "Python, SQL, Docker"}
    response = client.post("/analyze", json=body)
    assert response.status_code == 200
    assert response.json()["missing"] == ["Docker"]
    assert client.get("/history").json()[0]["score"] == response.json()["score"]


def test_api_rejects_empty_input():
    body = {"resume_text": "", "job_description": "Python"}
    assert TestClient(app).post("/analyze", json=body).status_code == 400
