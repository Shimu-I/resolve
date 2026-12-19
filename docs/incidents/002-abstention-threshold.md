# Incident 002: evidence threshold changed (controlled experiment EXP-001)

Not a production incident. We changed the setting on purpose to prove the gate and the diagnosis steps work.

**Symptom:** with `min_coverage` lowered from 0.5 to 0.0, questions the policies cannot answer get answered ("Do you ship to Antarctica by drone order?" is answered from the shipping policy).

**Evidence:** overall 1.00 to 0.92 and unanswerable accuracy 1.00 to 0.67 (2 questions). Latency unchanged, so speed would not have revealed it. The gate fails with exit code 1.

**Root cause:** `min_coverage` in `config.json` is the only thing stopping answers built on weak word overlap.

**Fix:** restore 0.5, gate passes.

**Opposite direction:** raising it to 0.9 was also bad: overall 0.88, with valid questions escalated (direct 0.82, scenario 0.50). The value has to be tuned against the eval set, not pushed to either end.

**Limits:** small hand-written set, keyword retrieval, offline mode. It shows the method, not a production result.
