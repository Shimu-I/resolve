from resolve import retrieval
from resolve.pipeline import CHUNKS, ask

def test_stemming_and_synonyms_match():
    assert retrieval.tokens("refunded") == retrieval.tokens("refund")
    assert retrieval.tokens("arrived") == retrieval.tokens("arrives")
    assert retrieval.tokens("broken") == retrieval.tokens("damaged")

def test_synonym_question_finds_damage_policy():
    assert retrieval.search("my package arrived broken", CHUNKS, 1)[0]["id"] == "damaged-1"

def test_rerank_is_traced(tmp_path):
    t = ask("How long do refunds take?", tmp_path / "t.db")
    assert t["rerank"] and set(t["rerank"][0]) == {"id", "before", "after"}
