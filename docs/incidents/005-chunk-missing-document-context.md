# Incident 005: correct chunk rejected for lack of document context (found by the eval set)

**Symptom:** "How fast is express shipping?" escalated to a human although the shipping policy answers it.

**Evidence before fix:** retrieval recall 0.94, direct accuracy 0.91 (was 1.00), overall 0.96. Gate failed (exit 1) on the drop against baseline.

**Diagnosis, including a wrong turn:** the trace showed the title-bonus reranker moving `shipping-1` from position 1 to 2, so I suspected the reranker first. Turning it off did not fix the question. The real cause was evidence coverage: the chunk ("Delivery times") does not contain the query words "fast" or "shipping", so coverage was 0.33, under the 0.5 threshold.

**Fix:** index each chunk together with its document title ("Shipping Policy"). Recall 1.00, overall 1.00, gate passes.

**Side finding:** the placeholder reranker showed no benefit on this data and did reorder a correct chunk, so it is off by default (`"rerank": false`) until a stronger reranker beats it.

**Still open:** three paraphrase questions (for example "Stop my monthly billing") fail because no words overlap. They are listed as known gaps and are the target for semantic retrieval.
