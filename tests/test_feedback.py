from pathlib import Path
from streamlit.testing.v1 import AppTest
from resolve.metrics import satisfaction
from resolve.pipeline import feedback, save_feedback

APP = str(Path(__file__).resolve().parent.parent / "app.py")

def test_feedback_roundtrip(tmp_path):
    db = tmp_path / "t.db"
    assert feedback(db) == [] and satisfaction([]) is None
    save_feedback("a", 1, db); save_feedback("b", -1, db); save_feedback("c", 1, db)
    assert sorted(feedback(db)) == [-1, 1, 1] and satisfaction(feedback(db)) == 2 / 3

def test_thumbs_up_in_app():
    before = len(feedback())
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.text_input[0].input("How do I reset my password?"); at.button[0].click().run()
    assert [b.label for b in at.button][1:] == ["👍 Helpful", "👎 Not helpful"]
    at.button[1].click().run()
    assert not at.exception and len(feedback()) == before + 1
