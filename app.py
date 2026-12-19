import os
import streamlit as st
try:
    for k in ("LLM_PROVIDER", "GROQ_API_KEY", "GROQ_MODEL"):
        if k in st.secrets:
            os.environ[k] = st.secrets[k]
except FileNotFoundError:
    pass
from resolve.metrics import summarize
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
        m = summarize(rows)
        c = st.columns(5)
        c[0].metric("Requests", m["requests"])
        c[1].metric("p50 ms", f"{m['p50']:.1f}")
        c[2].metric("p95 ms", f"{m['p95']:.1f}")
        c[3].metric("p99 ms", f"{m['p99']:.1f}")
        c[4].metric("Error rate", f"{m['error_rate']:.1%}")
        d = st.columns(3)
        d[0].metric("Escalation rate", f"{m['escalation_rate']:.1%}")
        d[1].metric("Avg tokens", f"{m['avg_tokens']:.0f}")
        d[2].metric("Estimated cost per request (USD)", f"{m['avg_cost_usd']:.5f}")
        st.caption("Latency per request (ms)")
        st.line_chart([r["latency_ms"] for r in rows])
        left, right = st.columns(2)
        left.caption("Outcomes")
        left.bar_chart(m["statuses"])
        if m["reasons"]:
            right.caption("Why requests were not answered")
            right.bar_chart(m["reasons"])
        if m["stage_p95"]:
            st.caption("p95 latency by stage (ms)")
            st.bar_chart(m["stage_p95"])
        pick = st.selectbox("Trace", [r["id"] for r in reversed(rows)])
        st.json(next(r for r in rows if r["id"] == pick))
