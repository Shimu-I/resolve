"""HTTP API for Resolve. Run: uvicorn resolve.api:app"""
import os
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from . import pipeline
from .metrics import satisfaction, summarize

app = FastAPI(title="Resolve", docs_url="/api/docs", openapi_url="/api/openapi.json")

class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)

class Rating(BaseModel):
    trace_id: str = Field(min_length=1, max_length=32)
    rating: int = Field(ge=-1, le=1)

def admin(token):
    """Engineering endpoints expose prompts and internals: require ADMIN_TOKEN when it is set."""
    expected = os.getenv("ADMIN_TOKEN")
    if expected and token != expected:
        raise HTTPException(status_code=401, detail="Admin token required")

@app.get("/api/health")
def health():
    return {"status": "ok", "config": pipeline.CFG["config_version"], "documents": len(pipeline.CHUNKS)}

@app.post("/api/ask")
def ask(body: Question):
    t = pipeline.ask(body.question.strip())
    return {"id": t["id"], "answer": t["answer"], "status": t["status"],
            "citations": t["citations"], "latency_ms": round(t["latency_ms"], 1)}

@app.post("/api/feedback")
def feedback(body: Rating):
    if body.rating == 0:
        raise HTTPException(status_code=422, detail="rating must be 1 or -1")
    pipeline.save_feedback(body.trace_id, body.rating)
    return {"ok": True}

@app.get("/api/metrics")
def metrics(x_admin_token: str | None = Header(default=None)):
    admin(x_admin_token)
    rows = pipeline.traces()
    return {**summarize(rows), "satisfaction": satisfaction(pipeline.feedback())}

@app.get("/api/traces/{trace_id}")
def trace(trace_id: str, x_admin_token: str | None = Header(default=None)):
    admin(x_admin_token)
    for t in pipeline.traces():
        if t["id"] == trace_id:
            return t
    raise HTTPException(status_code=404, detail="Trace not found")
