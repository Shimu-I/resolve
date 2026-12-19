import json, sys, tempfile, time
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from resolve.metrics import percentile, summarize
from resolve.pipeline import ask, traces

HERE = Path(__file__).parent
MIN_CATEGORY, MIN_OVERALL, MAX_DROP, MIN_RECALL = 0.8, 0.9, 0.02, 0.95

def evaluate():
    db = Path(tempfile.mkdtemp()) / "eval.db"
    per, gaps, fails, recall = defaultdict(list), [], [], []
    for c in json.loads((HERE / "questions.json").read_text()):
        t = ask(c["q"], db)
        if c["expect"] and c["expect"] != "clarify":
            recall.append(c["expect"] in [r["id"] for r in t.get("retrieved", [])])
            ok = t["status"] == "answered" and c["expect"] in t["citations"]
        else:
            ok = t["status"] == "escalated"
        if c["expect"] == "clarify":
            ok = t["status"] == "clarify"
        if c.get("known_gap"):
            gaps.append((c["q"], ok))
        else:
            per[c["cat"]].append(ok)
            if not ok:
                fails.append(f'{c["q"]} -> {t["status"]} {t["citations"]}')
    cats = {k: sum(v) / len(v) for k, v in per.items()}
    allv = [x for v in per.values() for x in v]
    p95 = percentile([t["latency_ms"] for t in traces(db)], 95)
    return {"overall": sum(allv) / len(allv), "categories": cats, "known_gaps": gaps, "failures": fails, "p95_ms": p95, "retrieval_p95_ms": summarize(traces(db))["stage_p95"].get("retrieval", 0.0), "retrieval_recall": sum(recall) / len(recall)}

def main():
    r = evaluate()
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / f"run-{int(time.time())}.json").write_text(json.dumps(r, indent=1))
    base_file = HERE / "baseline.json"
    base = json.loads(base_file.read_text()) if base_file.exists() else None
    problems = [f"FAIL: {f}" for f in r["failures"]]
    if r["overall"] < MIN_OVERALL:
        problems.append(f'overall {r["overall"]:.2f} below {MIN_OVERALL}')
    if r["retrieval_recall"] < MIN_RECALL:
        problems.append(f'retrieval recall {r["retrieval_recall"]:.2f} below {MIN_RECALL}')
    for k, v in r["categories"].items():
        if v < MIN_CATEGORY:
            problems.append(f"category {k} {v:.2f} below {MIN_CATEGORY}")
        if base and k in base["categories"] and v < base["categories"][k] - MAX_DROP:
            problems.append(f'category {k} dropped from {base["categories"][k]:.2f} to {v:.2f}')
    if "--update-baseline" in sys.argv:
        if problems:
            print("Not updating baseline while the gate is failing.")
        else:
            base_file.write_text(json.dumps({"overall": r["overall"], "categories": r["categories"]}, indent=1))
            print("Baseline updated.")
    print(f'retrieval recall@k {r["retrieval_recall"]:.2f}')
    print(f'overall {r["overall"]:.2f} | ' + " | ".join(f"{k} {v:.2f}" for k, v in r["categories"].items()))
    for q, ok in r["known_gaps"]:
        print(f'known gap ({"now passing" if ok else "still failing"}): {q}')
    print("\n".join(problems) or "Gate passed.")
    return 1 if problems else 0

if __name__ == "__main__":
    sys.exit(main())
