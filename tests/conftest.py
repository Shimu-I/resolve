import os, tempfile
os.environ["RESOLVE_DB"] = os.path.join(tempfile.mkdtemp(), "test_traces.db")  # keep tests off the real traces
