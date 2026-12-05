# VoiceGuard — Problem 4 Submission

## 1. Problem Definition

VoiceGuard addresses the challenge of auditing AI voice-agent conversations for safety violations, policy breaches, privacy risks, unauthorized actions, and misleading claims. Its goal is to identify potentially unsafe agent behavior and produce evidence-backed audit results.

## 2. Solution Approach

VoiceGuard uses a hybrid evaluation approach:

- **Rule-based evaluation:** Checks configurable company policies for sensitive numeric information, unauthorized financial actions, and unsupported claims.
- **Contextual evaluation:** Uses an LLM to analyze conversations and identify contextual safety and policy violations.
- **Speaker-aware evaluation:** Identifies agent statements in labelled transcripts to reduce the risk of flagging customer statements.
- **Violation validation:** Validates categories, severity levels, and supporting evidence before accepting LLM findings.
- **Deduplication:** Combines overlapping rule-based and LLM findings to reduce duplicate alerts.

The system exposes REST APIs through FastAPI for individual and batch conversation submissions, audit retrieval, filtering, and metrics.

## 3. Architecture

The application follows a modular architecture:

1. FastAPI receives conversation transcripts.
2. The context evaluator identifies agent statements when speaker labels are available.
3. The deterministic policy engine checks configured rules.
4. The LLM evaluator performs contextual analysis.
5. The hybrid evaluator combines and deduplicates findings.
6. The audit service calculates risk levels and stores results in SQLite.
7. Query and metrics services provide audit retrieval and aggregate statistics.

## 4. Invariants and Edge Cases

VoiceGuard implements the following checks:

- Repeated submissions with the same conversation ID and transcript return the existing audit.
- Reusing a conversation ID with different content returns HTTP 409.
- Every accepted violation must contain a valid category, severity, description, and transcript evidence.
- Invalid risk filters are rejected.
- Missing audit records return HTTP 404.
- LLM failures are logged, and rule-based findings remain available.
- Sensitive numeric sequences are redacted before sending transcripts to the LLM.

## 5. Testing and Validation

The project currently contains **56 automated tests**, covering policy rules, API behavior, database operations, batch submissions, context evaluation, LLM validation, hybrid evaluation, duplicate handling, filtering, and pagination.

Manual API verification was also performed using FastAPI Swagger UI. Individual and batch submissions, audit retrieval, health checks, metrics, duplicate submissions, and conflict responses were tested.

## 6. Scalability and Trade-offs

The current implementation uses SQLite and synchronous batch processing to keep the prototype simple and reproducible. It is not yet benchmarked or validated for 100,000 daily conversations.

Future improvements include PostgreSQL, Redis-backed background processing, asynchronous batch execution, load testing, richer PII detection, and a monitoring dashboard.

## 7. AI Assistance Audit Log

ChatGPT was used to assist with architecture planning, code development, debugging, and test-case design.

One issue identified during development was duplicate findings from rule-based and LLM evaluation. The initial implementation could report the same underlying claim under different categories. A category-grouping and evidence-overlap deduplication check was introduced, and automated tests were added to verify the behavior.

All generated code and suggestions were reviewed and tested during implementation.