# Progress log

## Plan
- [ ] Stage 1 RAG app (partial: ingestion, keyword retrieval, citations, abstention, escalation flag; missing reranker, embeddings, 30-50 docs, feedback)
- [ ] Stage 2 evaluation (partial: 12 questions of 100-150; no faithfulness or context metrics)
- [ ] Stage 3 tracing (partial: stages, tokens, errors, latency; missing reranking, CPU and memory)
- [ ] Stage 4 dashboard (partial: p50, p95, errors, cost, trace viewer; missing p99, history, comparison)
- [ ] Stage 5 CI gating (workflow written, not yet run on GitHub)
- [ ] Stage 6 experiments and incident reports
- [x] GitHub push (owner)
- [ ] Deployment (owner)

## Log
### 2026-12-12
- Built the first slice.
- Found the first eval set too easy: it passed with abstention disabled. Added two harder unanswerable questions.
- Found incident 001 (open).

## Incident 001: wrong answer to a late-refund question (OPEN)
- Symptom: "Can I get a refund after 90 days?" is answered with refund processing time.
- Cause: abstention checks only word overlap, not whether the evidence answers the question.
- Planned fix: add this case to the eval set, then an answerability check with embeddings or the LLM.
- Before/after: pending.

- Owner set up the project locally and the app loaded. Setup issues: unzip stopped on existing files; venv was not active in a new terminal.
- Added environment and git commands to the root README.
- Pushed to GitHub. SSH failed (wrong account, then new key not accepted), so switched to HTTPS with a token.
- Default branch was `master` and could not be changed, so the project was moved onto `master` (old README kept in local branch `old-readme`).
- CI result on GitHub: not yet reported.
