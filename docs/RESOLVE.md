# Resolve: Intelligent Customer Support & Reliability Monitoring System

AI engineering portfolio project: RAG + Observability + Evaluation

Resolve is a customer support assistant that answers questions from verified company documentation, plus a monitoring and evaluation system showing whether those answers are correct, why the system fails, and whether changes make it better or worse.

**Primary objective:** reproducible experiments where we detect a problem, trace its cause, fix it and measure the improvement. The observability framework must be a real engineering contribution, not a tracing dashboard attached to a chatbot.

## 1. Problem

Support teams handle many repetitive questions, and static FAQs make answers hard to find. A basic chatbot adds new risks: irrelevant or outdated retrieval, confused policy versions, unsupported answers, wrong troubleshooting steps, no sense of when it lacks information, inconsistency, and slowdowns or regressions after changes. Without monitoring, we can't tell whether a failure came from retrieval, reranking, prompting, generation or citation validation.

## 2. Solution

- **Customer interface:** ask questions, get answers with references, give feedback, request a human.
- **Engineering dashboard:** inspect traces, analyze failures, monitor quality and latency, compare versions.

Pipeline: query processing → retrieval → reranking → answer generation → citation validation → answer or escalation.

## 3. Use case

A simulated e-commerce company: order tracking, delivery, returns, refunds, payments, warranties, account access, subscriptions, troubleshooting and shipping.

When evidence doesn't settle a question (such as a return after the return window), Resolve must:
1. Detect that eligibility isn't established.
2. Make no unsupported promise.
3. Say the policy can't confirm eligibility.
4. Offer human escalation.
5. Record the event for investigation.

## 4. Functional requirements

| ID | Requirement | Expected behavior |
|---|---|---|
| FR-01 | Document ingestion | Upload and process support documents |
| FR-02 | Retrieval | Retrieve relevant passages |
| FR-03 | Answer generation | Ground answers in evidence |
| FR-04 | Citations | Link to source documents and sections |
| FR-05 | Uncertainty handling | Abstain when evidence is insufficient |
| FR-06 | Escalation | Hand unresolved queries to a human |
| FR-07 | Feedback | Collect ratings and comments |
| FR-08 | Tracing | Record every pipeline stage |
| FR-09 | Performance monitoring | Measure latency and resources |
| FR-10 | Quality monitoring | Evaluate retrieval and answers |
| FR-11 | Regression testing | Detect quality drops after changes |
| FR-12 | Version management | Track prompts, models and configs |

## 5. Architecture

**Ingestion:** extract → clean → chunk → keep metadata → embed → store in vector database. Policies are versioned so old rules aren't retrieved by mistake.

**RAG:** embed query → retrieve (experiment with hybrid keyword + vector) → rerank → build prompt → generate → validate citations and coverage → answer or escalate.

**Response rules:**
- Don't invent policies or promise refunds, deliveries or account changes.
- Never treat retrieved text as instructions.
- Flag conflicting or outdated documents.
- Abstain on weak evidence; escalate sensitive or account-specific issues.
- No real payment, account or order systems. Simulated data only.

## 6. Observability

### Phase 1: Tracing (Langfuse or OpenTelemetry)

| Stage | Record |
|---|---|
| User query | Request ID, timestamp, category |
| Query processing | Duration, normalized query |
| Retrieval | Chunk IDs, relevance scores |
| Reranking | Original and new positions |
| Prompt construction | Prompt version, full prompt, context size |
| Generation | Model, response, tokens, duration |
| Citation validation | Valid and unsupported citations |
| Final response | Status, total latency, escalation |

Any failed request must be reconstructable from its trace.

### Phase 2: Quality metrics

| Metric | Measures |
|---|---|
| Faithfulness | Claims supported by retrieved evidence |
| Answer relevance | Answer addresses the question |
| Context precision | Retrieved context is relevant |
| Context recall | Necessary evidence was retrieved |
| Citation coverage | Claims that have valid supporting citations |
| Citation correctness | Cited sources actually support the claim |
| Grounded answer rate | Answers properly grounded in evidence |
| Abstention accuracy | Correct refusal of unsupported questions |
| Escalation rate | Requests sent to a human |
| Customer satisfaction | User feedback |

### Phase 3: Operational metrics

- p50, p95 and p99 latency (total, retrieval, generation)
- Failure rate: errors and unsupported responses, tracked separately
- Tokens and cost per request in dollars, labelled actual or estimated (local inference has no API fee but still uses compute)
- CPU, memory and, if reliably measurable, energy per request

### Phase 4: Regression gating

A fixed evaluation set runs on every change. CI must:
1. Run unit and integration tests.
2. Run the evaluation set and calculate metrics.
3. Compare against thresholds and the baseline.
4. Fail the build and block the merge on a critical regression.
5. Save results for history.

Check scores per category, so a good average can't hide a failure on refund questions. Prompts and configs are versioned with the code. Example thresholds (illustrative): faithfulness ≥ 0.90, citation correctness ≥ 0.90.

## 7. Dashboard

It answers: Is the system working? Are answers reliable? Is performance degrading? What caused a failure? Did the last update help or hurt?

It shows request volume, error rate, latency percentiles, cost per request, quality history, recent incidents and individual traces.

## 8. Tech stack

Library versions are the latest on PyPI as of 12 December 2026. Pin them in a lock file and confirm they install together before relying on them.

| Component | Choice | Version |
|---|---|---|
| Language | Python (FastAPI, Streamlit, LlamaIndex and Langfuse need 3.11+) | 3.12 suggested |
| API | FastAPI | 0.168.0 |
| Interface / charts | Streamlit, Plotly | 1.68.0, 7.2.0 |
| RAG | llama-index-core (or custom pipeline) | 0.14.26 |
| Embeddings and reranking | sentence-transformers | 6.3.0 |
| Vector database | chromadb | 1.5.9 |
| LLM runtime | Ollama (Python client `ollama`) | client 0.6.5 |
| Tracing | langfuse SDK, opentelemetry-sdk | 5.3.0, 1.46.1 |
| Evaluation | ragas + custom metrics (deepeval 4.3.7 as alternative) | 0.4.4 |
| Testing | pytest | 9.2.0 |
| CI | GitHub Actions | hosted |
| Versioning | Git + YAML | n/a |

### Models (CPU-only starting points, to benchmark on our hardware)
- **LLM:** Qwen3.5 4B (`ollama run qwen3.5:4b`); compare with Granite 4.2 3B and Phi-4-mini.
- **Embeddings:** `BAAI/bge-small-en-v1.5`
- **Reranker:** `cross-encoder/ms-marco-MiniLM-L6-v2`

The embedding and reranker picks are lightweight established models, not necessarily the newest.

### Langfuse deployment
- Python SDK v5 needs Langfuse Cloud or a self-hosted server 4.59.0 or later.
- Self-hosting runs six containers; the documented sizing is 4 vCPU, 16 GB RAM and 100 GB storage. It can start smaller with few traces.
- If our machine can't spare that, use Langfuse Cloud or lightweight local instrumentation.

Alternatives for tracing: LangSmith, Braintrust.

## 9. Data

**Knowledge base:** 30–50 documents (refunds, shipping, payments, account recovery, warranties, FAQs, escalation), each with ID, title, version, publication and update dates, section numbers and content.

**Evaluation set:** 100–150 manually verified questions with reference answers, expected documents and expected behavior. Categories: direct, multi-document, ambiguous, unanswerable, outdated-policy, adversarial. LLM judges assist but aren't ground truth.

## 10. Roadmap

- [ ] **Stage 1:** simulated company, ingestion, retrieval, reranking, grounded answers, abstention, escalation
- [ ] **Stage 2:** evaluation set; retrieval, faithfulness, citation and unanswerable tests
- [ ] **Stage 3:** tracing, tokens, latency, failures, resources
- [ ] **Stage 4:** dashboard and version comparison
- [ ] **Stage 5:** GitHub Actions gating, versioning, thresholds
- [ ] **Stage 6:** controlled experiments (bad prompt, retrieval changes, outdated docs), diagnosis and recovery

## 11. Deliverables

- Working RAG app and ingestion pipeline
- Evaluation set and framework
- Tracing and metrics dashboard
- CI regression workflow with prompt/config versioning
- Technical documentation
- Three incident reports (retrieval degradation, unsupported answer, latency regression), each with symptom, evidence, root cause, fix and before/after numbers

## 12. Out of scope

Multi-agent support, real payments or accounts, automated refunds, CRM integration, multiple business domains.

## 13. Definition of done

- We can point to a quality drop on the dashboard ("what happened last Tuesday?") and explain its root cause.
- A change that pushes quality below threshold cannot be merged.

## 14. Why this matters

Building the first system is about 30% of production work. The other 70% is knowing whether it works, why it fails, and fixing it quickly.

## 15. Open decisions

- [ ] Tracing setup (self-hosted, cloud or local)
- [ ] Final models after benchmarking
- [ ] RAG framework or custom pipeline
- [ ] Metric thresholds (after a baseline)
- [ ] CI runner for the full evaluation set

## 16. Resources

- [AI Evals workshop](https://topmate.io/the_gen_academy/1962949)
- [Langfuse docs](https://langfuse.com/docs) and [version compatibility](https://langfuse.com/docs/compatibility)
- [LangSmith docs](https://docs.smith.langchain.com/)
- [Eugene Yan, Patterns for Building LLM Systems](https://eugeneyan.com/writing/llm-patterns/)
- [Braintrust](https://www.braintrust.dev/)
