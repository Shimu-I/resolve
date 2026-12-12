# Test record

## Tested by Claude (2026-12-12, build sandbox, Python 3.12, offline mode)
| Test | Result |
|---|---|
| pytest (2 tests) | Pass |
| Eval gate, 12 questions | Pass, 1.0 citation and abstention accuracy (small hand-written set, not a quality claim) |
| Gate with abstention disabled | Fails as intended (abstention 0.6) |
| Streamlit ask + dashboard, automated | No exceptions |
| Late-refund question | Fails (incident 001) |

## Not tested
Ollama, Groq, GitHub Actions, deployment, browser appearance, concurrent use.

## Tested by owner
| Date | What | Result | Notes |
|---|---|---|---|
| | Run app locally | | |
| | Ask 5 of your own questions | | |
| | Push to GitHub, CI passes | | |
| | Deploy | | |
