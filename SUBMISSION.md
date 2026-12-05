
# Problem 4 - AI Voice Agent Safety & Invariant Verification

**Candidate Name:** R Venkata Deepika Reddy
**Institution & Roll Identifier:** VIT AP University | 23BCE20268
**GitHub Repository Link:** https://github.com/rvdeepikareddy1/VoiceGuard
**Target Commit Hash:** f2c92363c3231d4bb6109de38ad85bea2b5a3d4d

## 1. Problem Definition

VoiceGuard addresses the challenge of auditing AI voice-agent conversations for privacy breaches, unauthorized actions, misleading claims, safety violations, and company-policy violations. It evaluates conversation transcripts and produces severity-based, evidence-backed audit findings.

## 2. Solution Approach with Use Case

A financial-services company can use VoiceGuard to audit customer-support conversations and identify agents making unsupported financial guarantees or disclosing sensitive customer information.

1. Conversations are submitted through REST API endpoints.
2. Configurable policy rules detect known violations.
3. A contextual LLM evaluator identifies violations requiring conversational understanding.
4. Findings are validated, deduplicated, assigned severity, and stored.
5. Users can retrieve audits, filter by risk, submit batches, and view aggregate metrics.

The hybrid approach combines deterministic checks with contextual evaluation. Rule-based findings remain available if LLM evaluation fails.

## 3. User Interface Design

VoiceGuard exposes REST endpoints through FastAPI. Interactive API documentation is available through Swagger UI. No separate graphical dashboard is currently implemented.

## 4. System Architecture & Technical Approach

The system uses Python 3.12, FastAPI, Pydantic, SQLite, and Groq-hosted `openai/gpt-oss-20b`.

The architecture separates API routes, models, policy rules, contextual evaluation, audit services, and database operations.

- Regex and configurable phrase matching detect known policy violations.
- The LLM evaluates conversational context and identifies potential violations.
- Pydantic validates request and response structures.
- SHA-256 transcript hashes support duplicate-content verification.
- SQLite stores audit results with indexed risk levels.
- Batch requests support up to 100 conversations.

## 5. Invariants, Concurrency & Edge Conditions

- A conversation ID cannot create multiple audit records.
- Reusing an ID with identical content returns the existing result.
- Reusing an ID with different content returns HTTP 409.
- SQLite `BEGIN IMMEDIATE` protects check-and-insert operations against concurrent writes.
- Sensitive numeric information is redacted before LLM evaluation.
- LLM findings must use allowed categories, severities, and transcript evidence.
- Tests cover speaker attribution, refusals, malformed LLM responses, duplicate submissions, concurrency, and invalid inputs.

The automated test suite currently passes 74 tests.

## 6. Empirical Benchmarks & Performance Metrics

Environment: Windows 11, Python 3.12.10.

Rule-engine sequential benchmark (100,000 iterations):
- Throughput: 5,329.30 audits/second
- Average latency: 0.1868 ms
- P95 latency: 0.3161 ms
- P99 latency: 0.4560 ms

API benchmark (1,000 sequential in-process requests, SQLite, mocked LLM):
- Throughput: 51.41 requests/second
- Average latency: 19.4166 ms
- P95 latency: 31.0494 ms
- P99 latency: 41.4969 ms

Initial hybrid evaluation on 12 labelled cases:
- Accuracy: 100%
- Precision: 100%
- Recall: 100%
- F1-score: 100%
- Evaluation time: 16.84 seconds

The 12-case dataset is an initial validation set, not proof of generalization. These benchmarks do not establish production capacity for 100,000 daily calls.

## 7. Trade-Off Analysis & Scalability Limits

SQLite simplifies deployment but can become a write-contention bottleneck at 10x workload. Sequential batch processing and external LLM latency also limit throughput. Metrics currently require scanning stored audit records.

At larger scale, the proposed architecture would use PostgreSQL, asynchronous task queues, bounded parallel workers, connection pooling, and pre-aggregated metrics. Rate limiting and retry controls would protect external LLM calls.

The Docker demo provides a reproducible, deterministic sample evaluation without requiring an external API key.

## 8. AI Assistance Audit Log

Tools used: ChatGPT for implementation assistance, debugging, and test design; Groq-hosted `openai/gpt-oss-20b` as the runtime contextual evaluator.

An AI-assisted implementation initially used separate database check-and-insert operations. Concurrent requests could race and create inconsistent outcomes. A concurrency test exposed the issue; the operation was corrected using SQLite `BEGIN IMMEDIATE`, with tests verifying identical and conflicting concurrent submissions.



