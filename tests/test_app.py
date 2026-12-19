from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")

def test_app_runs_and_dashboard_renders():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.text_input[0].input("How long do refunds take?"); at.button[0].click().run()
    assert not at.exception
    assert "p99 ms" in [m.label for m in at.metric]
