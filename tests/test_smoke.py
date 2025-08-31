from fastapi.testclient import TestClient
from backend.server import create_app

def test_read_root():
    client = TestClient(create_app())
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == "OK: scaffold ready"
