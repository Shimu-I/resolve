import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from resolve.pipeline import ask

cases = json.loads(Path(__file__).with_name("questions.json").read_text())
db = Path(tempfile.mkdtemp()) / "eval.db"
hit, abstain = [], []
for c in cases:
    t = ask(c["q"], db)
    if c["expect"]:
        ok = t["status"] == "answered" and c["expect"] in t["citations"]
        hit.append(ok)
    else:
        ok = t["status"] == "escalated"
        abstain.append(ok)
    if not ok:
        print("FAIL:", c["q"], t["status"], t["citations"])
scores = {"answer_citation_accuracy": sum(hit) / len(hit), "abstention_accuracy": sum(abstain) / len(abstain)}
print(scores)
sys.exit(0 if min(scores.values()) >= 0.9 else 1)
