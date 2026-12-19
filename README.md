# Resolve

A customer-support assistant that answers only from verified company documents, shows its sources, admits when it doesn't know, and comes with the monitoring and test tooling to prove it keeps working.

Most chatbot demos stop at "it answered". Resolve also records every step of every request, measures answer and retrieval quality, and blocks a code change from merging if quality drops.

**Live demo (current Streamlit version):** https://resolve-ckqjuksbrb8w4cuaaoxjxc.streamlit.app

## What it does

- **Grounded answers:** each answer cites the policy section it came from. If the evidence is weak, it escalates to a human instead of guessing.
- **Safe behaviour:** vague questions get a clarifying question, superseded policies are never served as current, and attempts to extract promises ("guarantee me a refund") are escalated.
- **Tracing:** every request records retrieved chunks, scores, ranking changes, prompt, response, tokens, per-stage timings, CPU and memory.
- **Metrics dashboard:** p50/p95/p99 latency, error and escalation rates, cost per request, customer satisfaction, per-stage latency.
- **Regression gate:** a fixed evaluation set runs in CI. The build fails if overall accuracy, any category, retrieval recall, or a comparison with the saved baseline gets worse.
- **Controlled experiments:** `python eval/experiment.py EXP-001` (also 002, 003) changes a setting on purpose and records what the metrics do. Findings are in `docs/incidents/`.

## Status

Working end to end in **offline mode**: answers are extracted from the matching document, with no language model, so it runs free and gives the same result every time. A path for Ollama (local) or Groq (hosted) exists in `resolve/llm.py` but has not been run yet. Retrieval is keyword-based (BM25 with stemming and synonyms); semantic search is the next planned step. The knowledge base is a small simulated e-commerce company, and the evaluation set is hand-written and small, so scores show the method rather than production quality.

## How it fits together

```
React chat (web/)  ──►  FastAPI (resolve/api.py)  ──►  pipeline (resolve/pipeline.py)
                                                         ├─ retrieval.py   keyword search over data/
                                                         ├─ guards         ambiguity, history, evidence, sensitive
                                                         ├─ llm.py         offline | ollama | groq
                                                         └─ SQLite traces + feedback
Streamlit (app.py) = internal engineering dashboard, reads the same traces
eval/ + GitHub Actions = quality gate on every push
```

## Quick start

You need Python 3.12 and, for the customer page, Node 22 or newer.

```bash
python3 -m venv ~/.venvs/resolve
source ~/.venvs/resolve/bin/activate
pip install -r requirements.txt -r requirements-dev.txt

cd web && npm install && npm run build && cd ..
uvicorn resolve.api:app          # customer chat at http://127.0.0.1:8000
streamlit run app.py             # engineering dashboard (second terminal)
```

While editing the page, run `uvicorn resolve.api:app --reload` and `cd web && npm run dev`, and open the address Vite prints. The API documentation is at `/api/docs`.

## Tests and the quality gate

```bash
python -m pytest -q              # Python tests
python eval/run_eval.py          # quality gate; exit code 1 if it fails
cd web && npm test               # page tests
```

The gate's rules live in `eval/run_eval.py`. The saved baseline is `eval/baseline.json`; update it only while the gate passes, with `python eval/run_eval.py --update-baseline`.

## Configuration

`config.json` holds the versioned settings (retrieval depth, evidence threshold, reranker switch). Prompts live in `prompts/`. Set `LLM_PROVIDER` to `ollama` or `groq` to use a model (Groq also needs `GROQ_API_KEY` and `GROQ_MODEL`). `ADMIN_TOKEN` protects the metrics and trace endpoints when set. Never commit keys.

## Project records

| File | Contents |
|---|---|
| `docs/RESOLVE.md` | Full specification |
| `docs/REQUIREMENTS.md` | Original requirements |
| `docs/DECISIONS.md` | Why each choice was made |
| `docs/PROGRESS.md` | Plan and log of every step |
| `docs/TESTING.md` | What was tested, by whom, with results |
| `docs/incidents/` | Root-cause write-ups with before and after numbers |
| `docs/experiments/` | Controlled experiment tables |
| `docs/DEV-GUIDE.md` | Git, patch and deployment how-to |

## Layout

`resolve/` application code · `web/` React customer page · `app.py` Streamlit dashboard · `data/` knowledge base and synonyms · `eval/` evaluation set, gate and experiments · `prompts/` and `config.json` versioned settings · `tests/` Python tests · `scripts/update.sh` patch helper · `.github/workflows/ci.yml` CI.
