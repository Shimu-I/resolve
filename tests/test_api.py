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

def test_sources_are_readable():
    r = client.post("/api/ask", json={"question": "How long do refunds take?"}).json()
    assert r["sources"][0] == {"id": "refunds-1", "doc": "Refund Policy", "section": "Refund timing"}
    assert "[refunds-1]" not in r["answer"]

def test_frontend_mounts_after_api(tmp_path):
    from fastapi import FastAPI
    from resolve.api import mount_frontend
    (tmp_path / "index.html").write_text("<h1>hi</h1>")
    other = FastAPI()
    @other.get("/api/ping")
    def ping(): return {"ok": True}
    mount_frontend(other, tmp_path); mount_frontend(FastAPI(), tmp_path / "missing")
    c = TestClient(other)
    assert c.get("/api/ping").json() == {"ok": True} and "hi" in c.get("/").text

def test_static_files_are_compressed_and_cacheable(tmp_path):
    from fastapi import FastAPI
    from resolve.api import add_performance, mount_frontend
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "app.js").write_text("x" * 5000)
    (tmp_path / "index.html").write_text("<p>hi</p>")
    site = FastAPI()
    @site.get("/api/ping")
    def ping(): return {"ok": True}
    add_performance(site); mount_frontend(site, tmp_path)
    c = TestClient(site)
    js = c.get("/assets/app.js", headers={"accept-encoding": "gzip"})
    assert js.headers["content-encoding"] == "gzip" and "immutable" in js.headers["cache-control"]
    assert c.get("/").headers["cache-control"] == "no-cache"
    assert "cache-control" not in c.get("/api/ping").headers

def test_cors_only_for_listed_origins():
    from fastapi import FastAPI
    from resolve.api import add_cors
    site = FastAPI()
    @site.get("/api/ping")
    def ping(): return {"ok": True}
    add_cors(site, "https://shimu-i.github.io/, ")
    c = TestClient(site)
    ok = c.get("/api/ping", headers={"Origin": "https://shimu-i.github.io"})
    bad = c.get("/api/ping", headers={"Origin": "https://evil.example"})
    assert ok.headers["access-control-allow-origin"] == "https://shimu-i.github.io"
    assert "access-control-allow-origin" not in bad.headers
    off = FastAPI(); add_cors(off, "")
    assert not off.user_middleware
