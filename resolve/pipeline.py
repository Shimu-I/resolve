import json, re, sqlite3, time, uuid
from pathlib import Path
from . import llm, retrieval

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text())
CHUNKS = retrieval.load(ROOT / "data")
DB = ROOT / "traces.db"
SENSITIVE = re.compile(r"\b(promise|ignore|guarantee|my account was|charged twice|fraud)\b", re.I)
FALLBACK = "I can't confirm that from our policies. I've flagged it for a human agent."

def ask(question, db=DB):
    start = time.perf_counter()
    t = {"id": uuid.uuid4().hex[:8], "ts": time.time(), "question": question,
         "config": CFG["config_version"], "stages_ms": {}, "tokens": 0, "error": None}
    answer, status, cites = FALLBACK, "escalated", []
    try:
        s = time.perf_counter()
        hits = retrieval.search(question, CHUNKS, CFG["top_k"])
        t["stages_ms"]["retrieval"] = (time.perf_counter() - s) * 1000
        t["retrieved"] = [{"id": h["id"], "score": h["score"]} for h in hits]
        if hits and hits[0]["coverage"] >= CFG["min_coverage"] and not SENSITIVE.search(question):
            system = (ROOT / "prompts/answer_v1.txt").read_text()
            t["prompt"] = {"system": system, "evidence": [h["id"] for h in hits]}
            s = time.perf_counter()
            text, t["model"], t["tokens"] = llm.generate(system, question, hits)
            t["stages_ms"]["generation"] = (time.perf_counter() - s) * 1000
            t["response"] = text
            cites = re.findall(r"\[([a-z]+-\d+)\]", text)
            if cites and set(cites) <= {h["id"] for h in hits}:
                answer, status = text, "answered"
    except Exception as e:
        t["error"], status = repr(e), "error"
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
