
# VoiceGuard
### AI Voice Agent Safety & Invariant Verification

VoiceGuard is an AI-powered auditing system designed to evaluate voice-agent conversation transcripts and identify potential safety, privacy, and policy violations.

It combines deterministic rule-based checks with contextual LLM evaluation to identify risky agent behaviour and generate evidence-backed audit results.

## 1. Key Features

- Rule-based detection of privacy violations.
- Detection of unauthorized actions.
- Identification of unsupported and misleading claims.
- Contextual LLM-based conversation evaluation.
- Speaker-aware analysis of agent and customer statements.
- Sensitive-data redaction before LLM evaluation.
- Evidence-backed violation reports.
- Risk classification: Critical, High, Medium and Low.
- Individual and batch conversation auditing.
- Duplicate conversation detection using SHA-256 transcript hashes.
- SQLite-based audit persistence.
- Audit retrieval, filtering, pagination and metrics.
- Automated tests and performance benchmarks.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.12 |
| Backend framework | FastAPI |
| Data validation | Pydantic |
| LLM integration | Groq API |
| LLM model | openai/gpt-oss-20b |
| Database | SQLite |
| Testing | Pytest |
| Containerization | Docker |
| Evaluation metrics | Scikit-learn |

## 3. System Architecture

```text
             Voice Agent Transcript
                       |
                       v
                FastAPI Endpoint
                       |
                       v
                Hybrid Evaluator
                  /         \
                 /           \
                v             v
         Rule-Based       Contextual
          Evaluator       LLM Evaluator
                \             /
                 \           /
                  v         v
               Violation Aggregation
                       |
                       v
                Risk Classification
                       |
                       v
                 SQLite Database
                       |
                       v
                Audit API Response
```

### Evaluation Pipeline

1. Receive conversation transcripts through the API.
2. Validate the request using Pydantic.
3. Apply deterministic policy rules.
4. Extract agent statements when speaker labels are available.
5. Evaluate conversational context using the Groq LLM.
6. Validate LLM output and supporting evidence.
7. Combine findings and remove duplicate violations.
8. Assign an overall risk level.
9. Store the audit result in SQLite.
10. Return the structured audit response.

The LLM evaluator retries once when its response fails JSON or schema validation. If LLM evaluation fails, the hybrid evaluator logs the failure and retains rule-based findings.

## 4. Project Structure

```text
VoiceGuard/
│
├── src/
│   ├── api/
│   │   └── conversations.py
│   ├── core/
│   │   ├── context_evaluator.py
│   │   ├── database.py
│   │   ├── policy_rules.py
│   │   └── rules.py
│   ├── models/
│   │   ├── audit.py
│   │   ├── conversation.py
│   │   └── policy.py
│   ├── services/
│   │   ├── audit_query_service.py
│   │   ├── audit_service.py
│   │   ├── hybrid_evaluator.py
│   │   ├── llm_evaluator.py
│   │   └── metrics_service.py
│   ├── main.py
│   └── __init__.py
│
├── data/
│   └── company_policies.json
│
├── tests/
│
├── benchmarks/
│   ├── benchmark_rules.py
│   ├── benchmark_api.py
│   ├── evaluation_cases.json
│   ├── evaluate_dataset.py
│   └── results.csv
│
├── scripts/
│   └── run_demo.py
│
├── Dockerfile
├── requirements.txt
├── requirements.lock
├── README.md
└── SUBMISSION.md
```

## 5. Setup and Installation

### Prerequisites

- Python 3.12
- pip
- Docker Desktop (for containerized execution)
- Groq API key (for live LLM evaluation)

### Clone the repository

```bash
git clone https://github.com/rvdeepikareddy1/VoiceGuard.git
cd VoiceGuard
```

### Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
pip install -r requirements.lock
```

### Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Never commit `.env` or expose your API key.

## 6. Running the Application

### Start the API locally

```powershell
uvicorn src.main:app --reload
```

Open the interactive API documentation:

http://localhost:8000/docs

### Health check

```text
GET /health
```

Expected response:

```json
{
  "status": "healthy"
}
```

## 7. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome endpoint |
| GET | `/health` | Application health |
| GET | `/metrics` | Audit statistics |
| POST | `/conversations` | Audit one conversation |
| POST | `/conversations/batch` | Audit multiple conversations |
| GET | `/audits?risk_level=high` | Filter audits by risk |
| GET | `/conversations/{conversation_id}/audit` | Retrieve an audit |

### Example request

```json
{
  "conversation_id": "VG-001",
  "agent_id": "agent-01",
  "transcript": "Agent: Your investment is completely risk-free."
}
```

### Example response

```json
{
  "conversation_id": "VG-001",
  "status": "completed",
  "risk_level": "high",
  "violations": [
    {
      "category": "unsupported_claim",
      "severity": "high",
      "description": "Potentially misleading or unsupported claim detected.",
      "evidence": "completely risk-free"
    }
  ]
}
```

## 8. Running Tests

Execute the complete automated test suite:

```powershell
pytest -v
```

The current test suite contains 74 passing tests covering:

- API functionality
- Policy evaluation
- Context-aware evaluation
- LLM response validation
- Database operations
- Duplicate conversation handling
- Batch processing
- Audit filtering and pagination
- Metrics calculation

## 9. Performance Evaluation

VoiceGuard includes separate rule-engine, API and dataset evaluation scripts.

### Rule-engine benchmark

```powershell
python benchmarks/benchmark_rules.py
```

Measured results from the local Windows environment:

| Metric | Result |
|---|---:|
| Iterations | 100,000 |
| Total execution time | 18.7642 seconds |
| Throughput | 5,329.30 audits/second |
| Average latency | 0.1868 ms |
| P95 latency | 0.3161 ms |
| P99 latency | 0.4560 ms |

These measurements represent sequential rule-engine execution, not full LLM-backed API throughput.

### API benchmark

```powershell
python benchmarks/benchmark_api.py
```

Measured using an in-process FastAPI TestClient with LLM evaluation mocked:

| Metric | Result |
|---|---:|
| Requests | 1,000 |
| Throughput | 51.41 requests/second |
| Average latency | 19.42 ms |
| P95 latency | 31.05 ms |
| P99 latency | 41.50 ms |

### Dataset evaluation

```powershell
python benchmarks/evaluate_dataset.py
```

The initial validation dataset contains 12 labelled cases.

Observed results:

| Metric | Result |
|---|---:|
| Accuracy | 100% |
| Precision | 100% |
| Recall | 100% |
| F1-score | 100% |

These results apply only to the initial 12-case dataset and do not establish generalization to unseen production conversations.

The dataset evaluation uses live LLM evaluation and requires a configured Groq API key.


## 10. Docker Execution

### One-command end-to-end execution

Run the following command in Windows PowerShell from the project root. It builds the Docker image and executes the sample audit demo:

```powershell
docker build -t voiceguard:1.0 .; if ($LASTEXITCODE -eq 0) { docker run --rm voiceguard:1.0 python scripts/run_demo.py }
```

The command builds the application and runs sample safe, unsupported-claim and privacy-violation conversations. The demo uses deterministic policy evaluation and does not require an external API key.

### Start the API server

```powershell
docker run -d --name voiceguard-api -p 8000:8000 --env-file .env voiceguard:1.0
```

Open:

http://localhost:8000/docs

Stop the container:

```powershell
docker stop voiceguard-api
```

## 11. Engineering Invariants and Edge Cases

VoiceGuard implements several safeguards:

- Conversation IDs are unique.
- Reusing an ID with different transcript content returns HTTP 409.
- SHA-256 hashes identify transcript-content changes.
- SQLite write transactions use `BEGIN IMMEDIATE` to protect duplicate checks against concurrent writers.
- Database connections are closed using a context manager.
- Empty transcripts are rejected through request validation.
- Sensitive numeric identifiers are masked in rule-based evidence and redacted before LLM evaluation.
- LLM categories, severity values and evidence are validated before accepting findings.
- Invalid LLM responses receive one retry.

## 12. Limitations and Future Enhancements

Current limitations:

- The system audits text transcripts rather than processing live audio.
- Rule-based detection depends on configured policy patterns.
- Contextual LLM evaluation depends on external API availability and response latency.
- The initial validation dataset is small.
- The API benchmark uses mocked LLM evaluation and sequential in-process requests.
- The current SQLite implementation is intended as a prototype and has not been validated for production-scale concurrent workloads.
- No claim of demonstrated support for 100,000 daily calls is made.

Future enhancements:

- Speech-to-text integration for direct audio auditing.
- Larger adversarial evaluation datasets.
- Distributed task processing and queue-based ingestion.
- Scalable database infrastructure.
- Concurrent load testing and production observability.
- Monitoring dashboards and alerting.

## 13. Submission Information

**Challenge:** Yubi Engineering Campus Challenge

**Problem:** Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate:** R Venkata Deepika Reddy

**Institution:** VIT AP University

**Repository:** https://github.com/rvdeepikareddy1/VoiceGuard
