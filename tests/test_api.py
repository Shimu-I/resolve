from fastapi.testclient import TestClient
from resolve.api import app

client = TestClient(app)

def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json()["status"] == "ok" and r.json()["documents"] > 0

def test_ask_then_feedback_then_metrics():
    r = client.post("/api/ask", json={"question": "How long do refunds take?"}).json()
    assert r["status"] == "answered" and "refunds-1" in r["citations"]
    assert client.post("/api/feedback", json={"trace_id": r["id"], "rating": 1}).json() == {"ok": True}
    m = client.get("/api/metrics").json()
    assert m["requests"] >= 1 and m["satisfaction"] is not None

def test_validation():
    assert client.post("/api/ask", json={"question": ""}).status_code == 422
    assert client.post("/api/ask", json={"question": "x" * 501}).status_code == 422
    assert client.post("/api/feedback", json={"trace_id": "a", "rating": 0}).status_code == 422

def test_admin_token_protects_internals(monkeypatch):
    monkeypatch.setenv("ADMIN_TOKEN", "secret")
    assert client.get("/api/metrics").status_code == 401
    assert client.get("/api/metrics", headers={"X-Admin-Token": "secret"}).status_code == 200
    tid = client.post("/api/ask", json={"question": "reset my password"}).json()["id"]
    assert client.get(f"/api/traces/{tid}").status_code == 401
    assert client.get(f"/api/traces/{tid}", headers={"X-Admin-Token": "secret"}).json()["id"] == tid
    assert client.get("/api/traces/nope", headers={"X-Admin-Token": "secret"}).status_code == 404
