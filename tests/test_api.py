from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_drift_endpoint():
    response = client.post("/api/v1/monitoring/drift", json={
        "reference": [1,2,3,4,5,6,7,8,9,10],
        "current": [1,2,3,4,5,6,7,8,9,10],
        "feature_name": "amount"
    })
    assert response.status_code == 200
    assert "psi" in response.json()
