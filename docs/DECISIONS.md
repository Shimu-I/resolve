# Decisions (2026-12-12)
| # | Decision | Why | Revisit when |
|---|---|---|---|
| 1 | Name is Resolve | Owner's choice | - |
| 2 | Free resources only | Owner requirement | - |
| 3 | BM25 keyword retrieval first | No downloads, fast, a baseline to beat | Adding embeddings and reranker |
| 4 | Offline extractive mode by default | Free, deterministic, runs in CI without a model | Never for CI smoke tests |
| 5 | Ollama locally, Groq for the deployed app | Free hosts are too small for a comfortable local model | Free limits change |
| 6 | SQLite traces | Zero setup | Moving to Langfuse |
| 7 | Streamlit Community Cloud | Free, deploys from GitHub. Hugging Face Docker/Gradio Spaces need a paid plan | Limits change |
| 8 | No FastAPI yet | Streamlit calls the pipeline directly | A second client needs an API |

Constraint: hosted disk is not permanent, so deployed traces can be lost on restart.

## Update delivery
Updates arrive as numbered git patches, applied with `git am` in the owner's folder
(`/mnt/DA6E520E6E51E433/projects_s/resolve`, Python venv: `.venv` inside the project).
The full zip is only for first-time setup.

## Repository
GitHub: `Shimu-I/resolve`, branch `master`, pushed over HTTPS with a Shimu-I token (the machine's SSH key belongs to another account).

## Coding sessions
Changes may also be made by Claude Code sessions on branches, merged by the owner through pull requests. Rules live in CLAUDE.md. Attribution lines are switched off in .claude/settings.json; to be verified on the first real commit.

## Gate rules
Overall at least 0.90, each category at least 0.80, and no category may fall more than 0.02 below the committed baseline. Known gaps are listed in the eval set and reported but do not fail the build. The baseline is only updated with `python eval/run_eval.py --update-baseline` and only while the gate passes.

## Reranker
The reranker is a lexical placeholder (title bonus). It exists so the trace and metrics are in place; a cross-encoder can replace it later and be measured against this one.

## Smooth experience plan (2026-12-20)
Goal: the customer experience should feel like a normal product, with no visible lag.

Where lag comes from today: Streamlit re-runs the whole script on every click and holds a live connection; the free host puts the app to sleep after idle time (first visit is slow); and a real language model on a CPU takes seconds per answer. The pipeline itself answers in about 2 ms.

Direction:
1. FastAPI backend (done in 0016: ask, feedback, metrics, traces, health; internals need `ADMIN_TOKEN` when set).
2. Customer chat as one plain HTML/CSS/JS page with no build step, so it loads instantly. Served by FastAPI first; can move to a free static host later so it appears instantly even while the backend wakes.
3. Streamlit stays as the internal engineering dashboard only.
4. Free backend hosts sleep when idle. Mitigate with a free keep-alive ping on `/api/health` and a visible "waking up" state in the page. Check the host's current free limits and terms before relying on this.
5. Stream answers word by word once a real model is connected, so long generations feel fast.

## Frontend: React (2026-12-20)
Owner chose React. Vite build, React 19, plain JavaScript, no UI framework, about 59 KB of script over the wire. Served by FastAPI from `web/dist` (gzip on, hashed files cached for a year, page itself never cached). The page pings `/api/health` on load to wake a sleeping host, explains the wait, and retries. Versions are pinned to releases at least two weeks old.

## Hosting split (2026-12-20)
Research (Dec 2026 comparisons): every free container host sleeps when idle. Render after 15 minutes (about a minute to wake; 750 free hours a month, 512 MB), Koyeb after an hour (sources disagree on whether a card is needed), Cloud Run scales to zero with short cold starts but requires a billing card. None is always-on.
Decision: the React page goes on GitHub Pages (static, always on, instant) and only the API runs on a sleeping host, using the Dockerfile. The page wakes the API on load and explains the wait. The API allows only the listed page origin (`ALLOWED_ORIGINS`). Render is the default choice because it needs no card in most reports; Cloud Run is the alternative if short cold starts matter more than avoiding a card.
