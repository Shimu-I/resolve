# Test record

## Automated tests (2026-12-12, build sandbox, Python 3.12, offline mode)
| Test | Result |
|---|---|
| pytest (2 tests) | Pass |
| Eval gate, 12 questions | Pass, 1.0 citation and abstention accuracy (small hand-written set, not a quality claim) |
| Gate with abstention disabled | Fails as intended (abstention 0.6) |
| Streamlit ask + dashboard, automated | No exceptions |
| Late-refund question | Fails (incident 001) |

## Not tested
Ollama, Groq, deployment, browser appearance, concurrent use.

## Tested by owner
| Date | What | Result | Notes |
|---|---|---|---|
| 2026-12-12 | Run app locally | Pass | Page loads at localhost:8505 (screenshot). Asking questions not yet reported |
| | Ask 5 of your own questions | | |
| 2026-12-12 | Push to GitHub | Pass | CI green on b2a5095 |
| | Deploy | | |

## Automated tests (incident 001 fix, offline mode)
| Test | Result |
|---|---|
| Eval gate with new cases, before fix | Fail, abstention 0.83 |
| Eval gate after fix, 14 questions | Pass, 1.0 and 1.0 |
| pytest (3 tests) | Pass |

## Automated tests (update 0008, offline mode)
| Test | Result |
|---|---|
| Gate, 22-question set | Pass, overall 1.00 (known gaps excluded: 2 still failing, 1 passing by luck) |
| Gate with abstention threshold removed | Fail (unanswerable 0.67, overall 0.89), exit code 1 |

## Automated tests (update 0009)
Feedback save and read, satisfaction maths, and a simulated thumbs-up click in the app: pass. Visual layout of the buttons not checked in a real browser.

## Automated tests (update 0010)
Experiment run EXP-001 completed; numbers in docs/experiments/EXP-001.md. pytest 9 passed and the gate passes on the restored config.

## Automated tests (update 0014, offline mode)
| Test | Result |
|---|---|
| pytest | 16 passed |
| Gate, 29 questions (3 known gaps reported) | Pass |
| Gate with `top_k` 1 and `candidates` 1 | Fail, exit 1 (recall 0.88) |
| EXP-001, EXP-002, EXP-003 | Run; tables in docs/experiments/ |

## Automated tests (update 0017)
| Test | Result |
|---|---|
| pytest | 23 passed |
| Web tests (Vitest, jsdom) | 5 passed: answer and sources, chip plus feedback, error and retry, disabled send, waking-up notice |
| Build | Passes; script 186 KB raw, about 59 KB gzipped |
| Live server | Page, script and API answered; API about 3 ms warm |
| Real browser, phone, screen reader | Not tested |

## Owner tests for 0017
| Date | What | Result | Notes |
|---|---|---|---|
| | Page looks right on desktop | | |
| | Page looks right on phone | | |
| | Chips, typing, Enter to send | | |
| | Thumbs feedback appears on the Streamlit dashboard | | |

## Owner-reported results
| Date | What | Result | Notes |
|---|---|---|---|
| 2026-12-20 | Patches 0005 to 0018 applied | Pass | git log shows all commits |
| 2026-12-20 | GitHub Actions runs #1 to #7 | Pass | Includes the React job (run #5) and the README commit (run #6) |

## Automated tests (update 0019)
Python 24 passed (new: CORS allows only listed origins). Web 5 passed. Page builds with and without a sub-path and API address.

**Not tested:** the Dockerfile (Docker is not available in the build environment), the pages.yml workflow, the Render deployment, CORS from a real browser, GitHub Pages hosting.
