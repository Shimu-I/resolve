# Resolve: Monitoring & Observability Requirements

Add monitoring and observability to Resolve's RAG system: tracing, latency, cost and quality metrics, and regression gating in CI.

## Why
Building the initial system is roughly 30% of production work. The other 70% is knowing whether it works, understanding why it fails, and fixing it quickly.

## Requirements

### Phase 1: Tracing
For every request, record:
- [ ] Retrieved chunks
- [ ] How the reranker reordered them
- [ ] The prompt sent to the model
- [ ] The response
- [ ] Tokens consumed

Tooling: Langfuse (recommended start: open source, self-hostable), LangSmith or Braintrust.

### Phase 2: Metrics over time
- [ ] Latency at p50 and p95, not just the average
- [ ] Cost per request in dollars
- [ ] Citation coverage: % of answers grounded in retrieved evidence
- [ ] Failure rate: errors or unsupported responses
- [ ] Dashboard showing these over time

### Phase 3: Regression gating
- [ ] Resolve evaluation dataset runs automatically in CI
- [ ] Build fails and merge is blocked if faithfulness or another key metric drops below threshold
- [ ] Prompts and config files are versioned alongside code

## Definition of done
- When asked what happened when quality degraded last Tuesday, we can point to the anomaly on a dashboard and walk through the root cause.
- A change that degrades quality below threshold cannot be merged.

## Open decisions
- [ ] Tracing tool
- [ ] Metric thresholds (set after measuring a baseline)
- [ ] CI platform
- [ ] Resolve stack details (language, framework, vector store, model)

## Resources
- [AI Evals workshop](https://topmate.io/the_gen_academy/1962949)
- [Langfuse docs](https://langfuse.com/docs): see Tracing and Scores/Evaluations
- [LangSmith walkthrough](https://docs.smith.langchain.com/): prompt versioning and tracing
- [Eugene Yan, Patterns for Building LLM Systems](https://eugeneyan.com/writing/llm-patterns/)
- [Braintrust](https://www.braintrust.dev/)
