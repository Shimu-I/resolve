# Incident 004: latency regression (controlled experiment EXP-003)

**Symptom:** requests slow down. Quality is unchanged (overall 1.00, recall 1.00), so the quality gate cannot see it.

**Evidence:** total p95 rose from about 0.7 ms to about 151 ms. Retrieval-stage p95 rose from 0.4 ms to 150.6 ms, so the dashboard's per-stage latency chart points straight at retrieval. Generation was untouched.

**Root cause:** a 150 ms delay added to the retrieval stage with the `debug_delay_ms` test setting.

**Fix:** remove the setting.

**Gap found:** CI has no latency check. Latency on shared CI runners is noisy, so a safe check needs repeated runs and a generous relative threshold. Not built yet.

**Limits:** the delay is simulated and the absolute numbers are from a tiny offline pipeline.
