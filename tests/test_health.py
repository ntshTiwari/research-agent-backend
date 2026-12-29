from fastapi.testclient import TestClient

from research_agent.main import app

client = TestClient(app)


def test_read_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
