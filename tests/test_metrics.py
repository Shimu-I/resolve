from resolve.metrics import percentile, summarize

def test_percentiles_nearest_rank():
    data = list(range(1, 101))
    assert (percentile(data, 50), percentile(data, 95), percentile(data, 99)) == (50, 95, 99)
    assert percentile([], 95) == 0.0

def test_p95_exposes_slow_tail_that_average_hides():
    lat = [10] * 95 + [1000] * 5
    assert sum(lat) / len(lat) < 100 and percentile(lat, 99) == 1000

def test_summarize():
    ts = [{"latency_ms": 10, "status": "answered", "cost_usd": 0, "tokens": 0, "stages_ms": {"retrieval": 1}},
          {"latency_ms": 30, "status": "escalated", "reason": "weak_evidence", "cost_usd": 0, "tokens": 0, "stages_ms": {}},
          {"latency_ms": 20, "status": "error", "cost_usd": 0, "tokens": 0, "stages_ms": {}}]
    s = summarize(ts)
    assert s["requests"] == 3 and s["p50"] == 20 and s["error_rate"] == 1 / 3
    assert s["reasons"] == {"weak_evidence": 1, "none": 1} and s["stage_p95"] == {"retrieval": 1}
