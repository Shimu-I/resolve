"""Run the evaluation under different configs and write a comparison table.
Usage: python eval/experiment.py EXP-001   (EXP-001, EXP-002 or EXP-003)
"""
import datetime, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from resolve import pipeline
from run_eval import evaluate

EXPERIMENTS = {
    "EXP-001": ("effect of the evidence threshold", {
        "baseline (min_coverage 0.5)": {},
        "no abstention threshold (0.0)": {"min_coverage": 0.0},
        "very strict threshold (0.9)": {"min_coverage": 0.9}}),
    "EXP-002": ("retrieval degradation", {
        "baseline (rerank off)": {},
        "title-bonus rerank on": {"rerank": True},
        "single candidate, top_k 1": {"candidates": 1, "top_k": 1}}),
    "EXP-003": ("latency regression", {
        "baseline": {},
        "150 ms added to retrieval": {"debug_delay_ms": 150}}),
}

def main(name):
    title, variants = EXPERIMENTS[name]
    original, rows = dict(pipeline.CFG), {}
    try:
        for label, change in variants.items():
            pipeline.CFG.clear(); pipeline.CFG.update(original); pipeline.CFG.update(change)
            rows[label] = evaluate()
    finally:
        pipeline.CFG.clear(); pipeline.CFG.update(original)
    lines = ["| Variant | Overall | Retrieval recall | p95 ms | Retrieval p95 ms | Failing questions |", "|---|---|---|---|---|---|"]
    for label, r in rows.items():
        lines.append(f"| {label} | {r['overall']:.2f} | {r['retrieval_recall']:.2f} | {r['p95_ms']:.1f} | {r['retrieval_p95_ms']:.1f} | {len(r['failures'])} |")
    body = (f"# {name}: {title}\n\nRun {datetime.date.today()}, offline mode (extractive answers, keyword retrieval). "
            "Latency is from the machine that ran it.\n\n" + "\n".join(lines) + "\n")
    out = Path(__file__).resolve().parent.parent / "docs" / "experiments"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{name}.md").write_text(body)
    print(body)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "EXP-001")
