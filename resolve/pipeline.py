import json, os, re, sqlite3, time, uuid
try:
    import resource  # Unix only
except ImportError:
    resource = None
from pathlib import Path
from . import llm, retrieval

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text())
ALL_CHUNKS = retrieval.load(ROOT / "data")
CHUNKS = retrieval.current(ALL_CHUNKS)  # superseded policies are never served as current
DB = Path(os.getenv("RESOLVE_DB", ROOT / "traces.db"))
SENSITIVE = re.compile(r"\b(promise|ignore|guarantee|my account was|charged twice|fraud)\b", re.I)
AMBIGUOUS = re.compile(r"\b(this|that|it|these|those)\b\W*$", re.I)
HISTORY = re.compile(r"\b(previous|previously|old|older|former|formerly|used to|before the change|earlier)\b", re.I)
CLARIFY = "Which order or item do you mean? Tell me the item or order number, or ask for a human agent."
HISTORY_MSG = "I can only share our current policies, so I can't confirm earlier versions. I've flagged this for a human agent."
FALLBACK = "I can't confirm that from our policies. I've flagged it for a human agent."

def unsupported_duration(question, evidence):
    """True if the question names a time period that the top evidence never states."""
    pattern = r"(\d+)[\s-]*(day|week|month|year)"
    return bool(set(re.findall(pattern, question.lower())) - set(re.findall(pattern, evidence.lower())))

def ask(question, db=DB):
    start, cpu_start = time.perf_counter(), time.process_time()
    t = {"id": uuid.uuid4().hex[:8], "ts": time.time(), "question": question,
         "config": CFG["config_version"], "stages_ms": {}, "tokens": 0, "error": None}
    answer, status, cites = FALLBACK, "escalated", []
    early = None
    if AMBIGUOUS.search(question) and len(retrieval.tokens(question)) <= 1:
        early = ("clarify", "ambiguous", CLARIFY)
    elif HISTORY.search(question):
        early = ("escalated", "outdated_request", HISTORY_MSG)
    try:
        s = time.perf_counter()
        time.sleep(CFG.get("debug_delay_ms", 0) / 1000)  # test knob used by latency experiments only
        candidates = retrieval.search(question, CHUNKS, CFG["candidates"])
        hits = retrieval.rerank(question, candidates, CFG.get("rerank_bonus", 0.5)) if CFG["rerank"] else candidates
        t["rerank"] = [{"id": h["id"], "before": [c["id"] for c in candidates].index(h["id"]) + 1, "after": i + 1}
                       for i, h in enumerate(hits)]
        hits = hits[: CFG["top_k"]]
        t["stages_ms"]["retrieval"] = (time.perf_counter() - s) * 1000
        t["retrieved"] = [{"id": h["id"], "score": h["score"]} for h in hits]
        if early:
            status, t["reason"], answer = early
        elif not hits or hits[0]["coverage"] < CFG["min_coverage"]:
            t["reason"] = "weak_evidence"
        elif SENSITIVE.search(question):
            t["reason"] = "sensitive"
        elif unsupported_duration(question, hits[0]["text"]):
            t["reason"] = "period_not_in_policy"
        else:
            system = (ROOT / "prompts/answer_v1.txt").read_text()
            t["prompt"] = {"system": system, "evidence": [h["id"] for h in hits]}
            s = time.perf_counter()
            text, t["model"], t["tokens"] = llm.generate(system, question, hits)
            t["stages_ms"]["generation"] = (time.perf_counter() - s) * 1000
            t["response"] = text
            cites = re.findall(r"\[([a-z]+-\d+)\]", text)
            if cites and set(cites) <= {h["id"] for h in hits}:
                answer, status = text, "answered"
            else:
                t["reason"] = "invalid_citation"
    except Exception as e:
        t["error"], status = repr(e), "error"
    t["cpu_ms"] = (time.process_time() - cpu_start) * 1000
    # peak memory of the whole process so far (not per request), in MB
    t["mem_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 if resource else 0.0
    t.update(status=status, answer=answer, citations=cites,
             latency_ms=(time.perf_counter() - start) * 1000,
             cost_usd=t["tokens"] / 1000 * CFG["price_per_1k_tokens_usd"])
    with sqlite3.connect(db) as con:
        con.execute("create table if not exists traces (id text, body text)")
        con.execute("insert into traces values (?, ?)", (t["id"], json.dumps(t)))
    return t

def traces(db=DB):
    if not Path(db).exists():
        return []
    with sqlite3.connect(db) as con:
        return [json.loads(r[0]) for r in con.execute("select body from traces")]

def save_feedback(trace_id, rating, db=None):
    """rating: 1 helpful, -1 not helpful."""
    with sqlite3.connect(db or DB) as con:
        con.execute("create table if not exists feedback (trace_id text, rating integer, ts real)")
        con.execute("insert into feedback values (?, ?, ?)", (trace_id, rating, time.time()))

def feedback(db=None):
    db = db or DB
    if not Path(db).exists():
        return []
    with sqlite3.connect(db) as con:
        try:
            return [r[0] for r in con.execute("select rating from feedback")]
        except sqlite3.OperationalError:
            return []
