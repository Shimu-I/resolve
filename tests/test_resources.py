from resolve.metrics import summarize
from resolve.pipeline import ask

def test_trace_records_cpu_and_memory(tmp_path):
    t = ask("How long do refunds take?", tmp_path / "t.db")
    assert t["cpu_ms"] >= 0 and t["mem_mb"] > 0

def test_summary_includes_resources():
    s = summarize([{"latency_ms": 1, "status": "answered", "cost_usd": 0, "tokens": 0, "stages_ms": {}, "cpu_ms": 4, "mem_mb": 90}])
    assert s["avg_cpu_ms"] == 4 and s["peak_mem_mb"] == 90
