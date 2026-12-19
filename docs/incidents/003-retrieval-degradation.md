# Incident 003: retrieval degradation hidden from answer accuracy (controlled experiment EXP-002)

**Symptom:** none visible to a customer. With `top_k` and `candidates` cut to 1, answer accuracy stays at 1.00.

**Evidence:** retrieval recall@k fell from 1.00 to 0.88. Offline answers only use the top chunk, so a missing second-best chunk did not change answers, but it would hurt any answer that needs more than one chunk, and it removes the fallback when the top chunk is wrong.

**Root cause:** the retrieval configuration returned too few chunks.

**Fix:** restore `top_k` 3 and `candidates` 5. Added a retrieval recall check (minimum 0.95) to the gate, so this change now fails the build (verified, exit code 1).

**Lesson:** judging only the final answer can hide a retrieval problem. Measure the stages separately.

**Limits:** offline, small set. With a real model the effect on answers may differ and should be measured.
