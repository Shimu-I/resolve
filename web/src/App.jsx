import { useEffect, useRef, useState } from "react";
import { ask, health, rate } from "./api.js";

const SUGGESTIONS = [
  "How long do refunds take?",
  "My order is marked delivered but I haven't received it",
  "How do I reset my password?",
  "How do I cancel my subscription?",
];
const BADGES = { escalated: "Passed to a human agent", clarify: "Need a little more detail" };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export default function App() {
  const [messages, setMessages] = useState([]);
  const [text, setText] = useState("");
  const [sending, setSending] = useState(false);
  const [conn, setConn] = useState("connecting");
  const [waking, setWaking] = useState(false);
  const endRef = useRef(null);
  const nextId = useRef(0);

  // Wake a sleeping backend while the visitor is still reading the page.
  useEffect(() => {
    let alive = true;
    const slow = setTimeout(() => alive && setWaking(true), 1500);
    (async () => {
      for (let i = 0; i < 30 && alive; i++) {
        try {
          await health();
          if (alive) { setConn("ready"); setWaking(false); }
          return;
        } catch {
          await sleep(2000);
        }
      }
      if (alive) { setConn("offline"); setWaking(false); }
    })();
    return () => { alive = false; clearTimeout(slow); };
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView?.({ behavior: "smooth", block: "end" });
  }, [messages, sending]);

  const add = (m) => setMessages((all) => [...all, { id: nextId.current++, ...m }]);

  async function send(question) {
    const q = question.trim();
    if (!q || sending) return;
    setText("");
    add({ role: "user", text: q });
    setSending(true);
    try {
      const r = await ask(q);
      add({ role: "assistant", text: r.answer, status: r.status, sources: r.sources, traceId: r.id });
    } catch {
      add({ role: "assistant", error: true, text: "Sorry, I couldn't reach the assistant.", retry: q });
    } finally {
      setSending(false);
    }
  }

  async function vote(id, traceId, value) {
    const set = (rated) => setMessages((all) => all.map((m) => (m.id === id ? { ...m, rated } : m)));
    set(value);
    try { await rate(traceId, value); } catch { set(undefined); }
  }

  const onKey = (e) => {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(text); }
  };

  return (
    <div className="app">
      <header className="top">
        <h1>Resolve</h1>
        <span className={`dot ${conn}`} role="status">
          {conn === "ready" ? "Online" : conn === "offline" ? "Offline" : "Connecting…"}
        </span>
      </header>

      {waking && conn === "connecting" && (
        <p className="notice" role="status">
          Waking up the assistant. The first visit can take up to a minute, and you can start typing now.
        </p>
      )}
      {conn === "offline" && (
        <p className="notice warn" role="alert">The assistant is unavailable right now. Please try again shortly.</p>
      )}

      <main className="log" role="log" aria-live="polite" aria-label="Conversation">
        {messages.length === 0 && (
          <section className="empty">
            <h2>How can we help?</h2>
            <p>Ask about orders, returns, refunds, payments or your account. Answers come with their source.</p>
            <div className="chips">
              {SUGGESTIONS.map((s) => (
                <button key={s} className="chip" onClick={() => send(s)}>{s}</button>
              ))}
            </div>
          </section>
        )}

        {messages.map((m) => (
          <article key={m.id} className={`msg ${m.role} ${m.error ? "error" : ""}`}>
            {m.status && BADGES[m.status] && <span className="badge">{BADGES[m.status]}</span>}
            <p>{m.text}</p>
            {m.sources?.length > 0 && (
              <ul className="sources" aria-label="Sources">
                {m.sources.map((s) => <li key={s.id}>{s.doc}: {s.section}</li>)}
              </ul>
            )}
            {m.retry && <button className="link" onClick={() => send(m.retry)}>Try again</button>}
            {m.traceId && (
              <div className="rate">
                {m.rated ? (
                  <span>Thanks for your feedback.</span>
                ) : (
                  <>
                    <button aria-label="Helpful" onClick={() => vote(m.id, m.traceId, 1)}>👍</button>
                    <button aria-label="Not helpful" onClick={() => vote(m.id, m.traceId, -1)}>👎</button>
                  </>
                )}
              </div>
            )}
          </article>
        ))}

        {sending && (
          <div className="msg assistant typing" aria-label="The assistant is typing">
            <span /><span /><span />
          </div>
        )}
        <div ref={endRef} />
      </main>

      <form className="composer" onSubmit={(e) => { e.preventDefault(); send(text); }}>
        <label htmlFor="q" className="sr">Ask a question</label>
        <textarea
          id="q" rows={1} maxLength={500} value={text} placeholder="Ask a question…"
          onChange={(e) => setText(e.target.value)} onKeyDown={onKey}
        />
        <button type="submit" disabled={sending || !text.trim()}>Send</button>
      </form>
    </div>
  );
}
