"""Run the evaluation under different configs and write a comparison table.
Usage: python eval/experiment.py EXP-001
"""
import datetime, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from resolve import pipeline
from run_eval import evaluate

VARIANTS = {
    "baseline (min_coverage 0.5)": {"min_coverage": 0.5},
    "no abstention threshold (0.0)": {"min_coverage": 0.0},
    "very strict threshold (0.9)": {"min_coverage": 0.9},
}

def main(name):
    original, rows, cats = dict(pipeline.CFG), {}, set()
    try:
        for label, change in VARIANTS.items():
            pipeline.CFG.update(original); pipeline.CFG.update(change)
            rows[label] = evaluate(); cats |= set(rows[label]["categories"])
    finally:
        pipeline.CFG.clear(); pipeline.CFG.update(original)
    cats = sorted(cats)
    head = "| Variant | Overall | " + " | ".join(cats) + " | p95 ms |"
    lines = [head, "|" + "---|" * (len(cats) + 3)]
    for label, r in rows.items():
        lines.append(f"| {label} | {r['overall']:.2f} | " + " | ".join(f"{r['categories'].get(c, 0):.2f}" for c in cats) + f" | {r['p95_ms']:.2f} |")
    body = (f"# {name}: effect of the evidence threshold\n\nRun {datetime.date.today()} in offline mode "
            "(extractive answers, keyword retrieval). "
            "Latency is on the machine that ran it.\n\n" + "\n".join(lines) + "\n")
    out = Path(__file__).resolve().parent.parent / "docs" / "experiments"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{name}.md").write_text(body)
    print(body)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "EXP-001")
