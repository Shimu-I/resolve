"""HTTP API for Resolve. Run: uvicorn resolve.api:app"""
import os
from pathlib import Path
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from . import pipeline
from .metrics import satisfaction, summarize

app = FastAPI(title="Resolve", docs_url="/api/docs", openapi_url="/api/openapi.json")

def add_performance(application):
    """Compress responses (about a third of the size) and set cache rules for the built web app."""
    application.add_middleware(GZipMiddleware, minimum_size=500)

    @application.middleware("http")
    async def cache_headers(request, call_next):
        response = await call_next(request)
        if request.url.path.startswith("/assets/"):  # Vite file names change when content changes
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        elif not request.url.path.startswith("/api/") and "cache-control" not in response.headers:
            response.headers["Cache-Control"] = "no-cache"
        return response

def add_cors(application, origins):
    """Allow the separately hosted web page to call this API. origins: comma-separated list."""
    allowed = [o.strip().rstrip("/") for o in origins.split(",") if o.strip()]
    if allowed:
        application.add_middleware(CORSMiddleware, allow_origins=allowed, allow_methods=["GET", "POST"],
                                   allow_headers=["Content-Type", "X-Admin-Token"], max_age=600)

add_performance(app)
add_cors(app, os.getenv("ALLOWED_ORIGINS", ""))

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

def sources(citation_ids):
    by_id = {c["id"]: c for c in pipeline.CHUNKS}
    return [{"id": i, "doc": by_id[i]["doc"], "section": by_id[i]["title"]} for i in dict.fromkeys(citation_ids) if i in by_id]

@app.post("/api/ask")
def ask(body: Question):
    t = pipeline.ask(body.question.strip())
    return {"id": t["id"], "answer": t["answer"].split(" [")[0] if t["status"] == "answered" else t["answer"],
            "status": t["status"], "citations": t["citations"], "sources": sources(t["citations"]),
            "latency_ms": round(t["latency_ms"], 1)}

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


def mount_frontend(application, folder):
    """Serve the built React app at / (after all /api routes). Does nothing if it has not been built."""
    if Path(folder).is_dir():
        application.mount("/", StaticFiles(directory=folder, html=True), name="web")

mount_frontend(app, Path(__file__).resolve().parent.parent / "web" / "dist")
