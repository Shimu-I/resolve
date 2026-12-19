from resolve.pipeline import ALL_CHUNKS, CHUNKS, ask

def test_ambiguous_question_asks_for_detail(tmp_path):
    t = ask("Can I return this?", tmp_path / "t.db")
    assert t["status"] == "clarify" and t["reason"] == "ambiguous" and "Which order" in t["answer"]

def test_outdated_policy_never_served(tmp_path):
    assert any(c["superseded"] for c in ALL_CHUNKS) and not any(c["superseded"] for c in CHUNKS)
    t = ask("What was the previous return policy?", tmp_path / "t.db")
    assert t["status"] == "escalated" and t["reason"] == "outdated_request"
    cur = ask("Can I return an item within 30 days?", tmp_path / "t.db")
    assert cur["status"] == "answered" and "legacyrefunds-1" not in cur["citations"]
