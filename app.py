import os, statistics
import streamlit as st
try:
    for k in ("LLM_PROVIDER", "GROQ_API_KEY", "GROQ_MODEL"):
        if k in st.secrets:
            os.environ[k] = st.secrets[k]
except FileNotFoundError:
    pass
from resolve.pipeline import ask, traces

st.title("Resolve")
chat, dash = st.tabs(["Support", "Engineering dashboard"])
with chat:
    q = st.text_input("How can we help?")
    if st.button("Ask") and q.strip():
        t = ask(q)
        st.write(t["answer"])
        st.caption(f"{t['status']} · trace {t['id']}")
with dash:
    rows = traces()
    if not rows:
        st.info("No requests yet.")
    else:
        lat = sorted(r["latency_ms"] for r in rows)
        p95 = lat[max(0, -(-95 * len(lat) // 100) - 1)]
        a, b, c, d = st.columns(4)
        a.metric("Requests", len(rows))
        b.metric("p50 ms", f"{statistics.median(lat):.1f}")
        c.metric("p95 ms", f"{p95:.1f}")
        d.metric("Errors", sum(r["status"] == "error" for r in rows))
        st.metric("Estimated cost per request (USD)", f"{sum(r['cost_usd'] for r in rows) / len(rows):.5f}")
        pick = st.selectbox("Trace", [r["id"] for r in reversed(rows)])
        st.json(next(r for r in rows if r["id"] == pick))
