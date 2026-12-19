import math
from collections import Counter

def percentile(values, p):
    """Nearest-rank percentile; 0.0 for no data."""
    if not values:
        return 0.0
    v = sorted(values)
    return v[max(1, math.ceil(p / 100 * len(v))) - 1]

def summarize(traces):
    n = len(traces)
    lat = [t["latency_ms"] for t in traces]
    stages = {}
    for t in traces:
        for name, ms in t.get("stages_ms", {}).items():
            stages.setdefault(name, []).append(ms)
    return {
        "requests": n,
        "p50": percentile(lat, 50), "p95": percentile(lat, 95), "p99": percentile(lat, 99),
        "error_rate": sum(t["status"] == "error" for t in traces) / n if n else 0.0,
        "escalation_rate": sum(t["status"] == "escalated" for t in traces) / n if n else 0.0,
        "avg_cost_usd": sum(t["cost_usd"] for t in traces) / n if n else 0.0,
        "avg_cpu_ms": sum(t.get("cpu_ms", 0) for t in traces) / n if n else 0.0,
        "peak_mem_mb": max((t.get("mem_mb", 0) for t in traces), default=0.0),
        "avg_tokens": sum(t["tokens"] for t in traces) / n if n else 0.0,
        "stage_p95": {k: percentile(v, 95) for k, v in stages.items()},
        "statuses": dict(Counter(t["status"] for t in traces)),
        "reasons": dict(Counter(t.get("reason", "none") for t in traces if t["status"] != "answered")),
    }

def satisfaction(ratings):
    """Share of helpful ratings, or None when there is no feedback."""
    return sum(r > 0 for r in ratings) / len(ratings) if ratings else None
