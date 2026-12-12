from resolve.pipeline import ask, traces

def test_answers_with_citation_and_trace(tmp_path):
    t = ask("How long do refunds take?", tmp_path / "t.db")
    assert t["status"] == "answered" and "refunds-1" in t["citations"]
    assert traces(tmp_path / "t.db")[0]["id"] == t["id"]

def test_abstains(tmp_path):
    assert ask("What is the weather on Mars?", tmp_path / "t.db")["status"] == "escalated"

def test_escalates_period_missing_from_policy(tmp_path):
    t = ask("Can I get a refund after 90 days?", tmp_path / "t.db")
    assert t["status"] == "escalated" and t["reason"] == "period_not_in_policy"
