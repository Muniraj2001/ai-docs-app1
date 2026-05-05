from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_create_doc():
    res = client.post("/documents", json={
        "title": "Test",
        "content": "Hello",
        "owner_id": 1
    })
    assert res.status_code == 200