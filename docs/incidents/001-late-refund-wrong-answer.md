# Incident 001: wrong answer to a late-refund question

**Symptom:** "Can I get a refund after 90 days?" was answered with the refund processing time, which does not address the question.

**Evidence:** found by hand while testing. Adding the question to the evaluation set made the gate fail: abstention accuracy 0.83 (exit code 1).

**Root cause:** abstention only checked word overlap between question and policy, not whether the evidence answers the question.

**Fix:** escalate when the question names a time period that the top evidence never states (trace reason `period_not_in_policy`). Abstention accuracy 0.83 to 1.00, gate passes.

**Limits:** a narrow rule. It does not understand meaning, so a late-return question without a number can still slip through, and "after 10 days" can escalate unnecessarily. A semantic or model-based check is still needed.
