# Resolve: instructions for coding sessions

Resolve is a document-grounded support assistant with tracing and a CI quality gate. Full spec: `docs/RESOLVE.md`. Decisions: `docs/DECISIONS.md`.

## Rules
- Free resources only. Offline mode (no model, no keys) must keep working in CI.
- Work on a new branch and open a pull request. Never push to `master`.
- Before finishing, run `python -m pytest -q` and `python eval/run_eval.py`. Both must pass.
- To fix a bug, first add the failing case to `eval/questions.json` and show it failing, then fix it, then show it passing.
- Update the docs in the same change: `docs/PROGRESS.md` (what and why), `docs/TESTING.md` (keep automated results separate from the owner's results), `docs/DECISIONS.md` (new choices).
- Only report what was actually run. Mark anything untested as untested.
- Commit messages and PR descriptions: plain and short, with no tool or author-attribution lines, trailers or footers.
- Do not commit secrets, `traces.db` or `.env` files.

## Layout
`resolve/` pipeline code, `app.py` Streamlit UI and dashboard, `data/` knowledge base, `eval/` evaluation set and gate, `prompts/` and `config.json` versioned settings, `scripts/update.sh` patch helper.
