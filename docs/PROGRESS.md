# Progress log

## Plan
- [ ] Stage 1 RAG app (partial: ingestion, keyword retrieval, citations, abstention, escalation flag; missing reranker, embeddings, 30-50 docs, feedback)
- [ ] Stage 2 evaluation (partial: 12 questions of 100-150; no faithfulness or context metrics)
- [ ] Stage 3 tracing (partial: stages, tokens, errors, latency; missing reranking, CPU and memory)
- [ ] Stage 4 dashboard (partial: p50, p95, errors, cost, trace viewer; missing p99, history, comparison)
- [ ] Stage 5 CI gating (runs green on GitHub; merge blocking ruleset not yet set)
- [ ] Stage 6 experiments and incident reports
- [x] GitHub push (owner)
- [ ] Deployment (owner)

## Log
### 2026-12-12
- Built the first slice.
- Found the first eval set too easy: it passed with abstention disabled. Added two harder unanswerable questions.
- Found incident 001 (open).

## Incident 001: wrong answer to a late-refund question (FIXED, narrow guard)
- Symptom: "Can I get a refund after 90 days?" is answered with refund processing time.
- Cause: abstention checks only word overlap, not whether the evidence answers the question.
- Fix: escalate when the question names a time period that the top evidence does not state. Trace records reason `period_not_in_policy`.
- Before/after (14 questions): abstention accuracy 0.83 (gate failed) to 1.0 (gate passed). Citation accuracy 1.0 both.
- Limits: does not judge meaning. "after the return period expired" (no number) can still slip through; "after 10 days" or "1 year" may escalate unnecessarily. A semantic or LLM answerability check is still needed.

- Owner set up the project locally and the app loaded. Setup issues: unzip stopped on existing files; venv was not active in a new terminal.
- Added environment and git commands to the root README.
- Pushed to GitHub. SSH failed (wrong account, then new key not accepted), so switched to HTTPS with a token.
- Default branch was `master` and could not be changed, so the project was moved onto `master` (old README kept in local branch `old-readme`).
- CI passed on GitHub for commit b2a5095 (owner screenshot).
- Added scripts/update.sh (apply patch, reset author to the local git user, run tests and gate, push). Removed tool names from the docs.
- Added CLAUDE.md and .claude/settings.json so coding sessions follow the project rules (branch + PR, tests, docs, no attribution lines). Not yet tried in a real session.
- Update 0007: metrics module (p50/p95/p99, error and escalation rates, per-stage p95, reasons) with unit tests; dashboard rebuilt on it with charts. Tests now write traces to a temporary database.
- Update 0008: knowledge base grown to 8 documents; eval set is now 22 questions in categories (direct, scenario, unanswerable, adversarial) plus known gaps; gate checks overall, per-category minimums and drop versus `eval/baseline.json`; each run is saved under `eval/results/` (not committed).
- Known gaps (reported, not gating): synonym match ("package arrived broken" should find the damaged-items doc), ambiguous question ("Can I return this?"), outdated-policy question. Planned fix: semantic retrieval and clarification handling.
- Update 0009: customer feedback (thumbs up or down) saved with the trace id; dashboard shows satisfaction. Covers FR-07.
- Update 0010: `python eval/experiment.py EXP-001` runs the eval under different configs and writes `docs/experiments/EXP-001.md`. First controlled experiment recorded as incident 002 (evidence threshold). Roadmap Stage 6 started: 1 of 3 incident reports (retrieval degradation and latency regression still to do).
- Update 0011: retrieval now stems words, maps synonyms (data/synonyms.json), retrieves 5 candidates and reranks them with a title bonus; the trace records each chunk's position before and after reranking. Eval reports retrieval recall@k. Synonym gap closed and moved into the gated set. Config version v2.
- Update 0012: vague questions ("Can I return this?") now get a clarifying question (status `clarify`); documents marked `status: superseded` are never served as current, and questions about earlier policies are escalated (`outdated_request`). Added a superseded 2025 refund document to test this. All three earlier known gaps are now closed and gated (eval set: 24 questions in 6 categories).
- Limit: both checks are simple pattern rules. A question like "Can I return the blue lamp?" is not ambiguous to them, and a history question without the usual wording would not be caught.
- Update 0013: each trace records CPU time and process memory; dashboard shows average CPU per request and peak memory. Memory is the process peak, not a per-request figure. Energy per request is not measured.
- Update 0014: experiments EXP-001 to EXP-003 re-run; incident reports 002 to 005 written from the real numbers (retrieval degradation, latency regression, unsupported answers via threshold, and a chunk-context defect found by the eval set). Chunks are now indexed with their document title. Reranker switched off by default. Gate now also requires retrieval recall of at least 0.95. Config v3. Roadmap Stage 6 has all three required incident types documented; they are controlled experiments, not production incidents.
- Open: no latency check in CI; 3 paraphrase known gaps need semantic retrieval; a real LLM path (Ollama or Groq) has not been exercised yet.
- Update 0015: CI now installs requirements.txt (tests import Streamlit since 0007; the old workflow installed only pytest and would have failed). Found while reviewing the stack, before it ran on GitHub.
- Update 0016: FastAPI backend (`resolve/api.py`) with ask, feedback, metrics, traces and health endpoints, input limits, optional admin token, 4 tests. Warm request about 2 ms on the build machine. Customer page and hosting change still to do. Dev test tools moved to requirements-dev.txt.
- Update 0017: React customer chat in `web/` (suggestion chips, source labels, thumbs feedback, retry on failure, waking-up notice, dark mode, keyboard and screen-reader support, reduced-motion respected). API now returns readable sources and strips the id from the answer text; responses are gzip-compressed and built files are cached. CI has a second job for the web app. 5 page tests and 23 Python tests pass.
- Not done: the page has not been looked at in a real browser or on a phone; hosting of the React and API app is not set up; the Streamlit deployment still shows the old interface.
- Update 0018: root README rewritten (description, status, architecture, quick start, tests, config, docs index); owner-specific git and patch steps moved to docs/DEV-GUIDE.md; incident 001 written up in docs/incidents/.
- Owner confirmed all patches 0005 to 0018 applied and pushed; GitHub Actions runs #1 to #7 green, including the React job.
- Update 0019: deployment preparation. API allows a separate page origin (CORS, off unless `ALLOWED_ORIGINS` is set); page reads `VITE_API_URL` and `VITE_BASE`; Dockerfile for the API; `pages.yml` workflow publishes the page to GitHub Pages. Nothing deployed yet.
- Update 0020: virtual environment renamed to the standard `.venv` inside the project; docs and update script updated. Owner adds `.venv/` to .gitignore by command (their .gitignore has local edits).
