# Incident 002: weaker evidence threshold lets unsupported answers through (controlled experiment)

Not a production incident. We changed the configuration on purpose to prove the gate and the diagnosis steps work.

**Symptom:** with `min_coverage` lowered from 0.5 to 0.0, questions the policies cannot answer start getting answers ("Do you ship to Antarctica by drone order?" is answered from the shipping policy).

**Evidence (EXP-001, offline mode):** unanswerable accuracy 1.00 to 0.67, overall 1.00 to 0.89. The gate fails (exit code 1) on the overall minimum, the unanswerable category minimum, and the drop against the baseline. Latency is unchanged, so speed alone would not have revealed it.

**Root cause:** `min_coverage` in `config.json` is the only thing stopping answers built on weak word overlap.

**Fix:** restore `min_coverage` to 0.5. Gate passes again with overall 1.00.

**Opposite direction:** raising it to 0.9 also hurt, with direct accuracy falling to 0.90 because valid questions were escalated. The value needs to be tuned against the eval set, not pushed to either end.

**Limits:** this ran on a small, hand-written question set with keyword retrieval. It shows the method, not a production result.
