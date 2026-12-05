
# VoiceGuard
### AI Voice Agent Safety & Invariant Verification

VoiceGuard is an AI-powered auditing system designed to evaluate AI voice-agent conversations and identify potential safety, privacy, policy, and compliance violations.

It combines deterministic rule-based checks with contextual Large Language Model (LLM) evaluation to identify suspicious agent behaviour and generate structured audit results.

## Problem Statement

AI voice agents can produce misleading claims, disclose sensitive information, or perform unauthorized actions.

VoiceGuard aims to automatically audit conversation transcripts, identify potential violations, classify their severity, and maintain auditable records.

## Features

- Conversation ingestion through REST APIs.
- Single and batch conversation processing.
- Configurable company policies.
- Rule-based violation detection.
- Contextual LLM-based evaluation.
- Hybrid evaluation combining both approaches.
- Agent and customer speaker identification.
- Detection of privacy-related information.
- Detection of unsupported claims.
- Detection of potentially unauthorized actions.
- Severity classification: Critical, High, Medium, Low.
- Duplicate violation filtering.
- Audit result persistence using SQLite.
- Retrieval of previous audit records.
- Risk-based filtering and pagination.
- Audit metrics and risk distribution.
- Duplicate conversation ID protection.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.12 |
| Backend framework | FastAPI |
| Data validation | Pydantic |
| LLM provider | Groq API |
| LLM model | openai/gpt-oss-20b |
| Database | SQLite |
| Testing | Pytest |
| API documentation | Swagger UI |

## Architecture

VoiceGuard follows a modular architecture.

1. **Conversation Ingestion:** Receives conversation transcripts through REST APIs.
2. **Context Extraction:** Identifies statements made by the AI agent.
3. **Rule-Based Evaluation:** Checks conversations against configurable company policies.
4. **LLM Evaluation:** Uses an LLM to identify contextual safety and policy violations.
5. **Hybrid Evaluation:** Combines findings and removes duplicate violations.
6. **Risk Classification:** Assigns an overall risk level.
7. **Audit Persistence:** Stores structured audit results in SQLite.
8. **Metrics and Retrieval:** Provides APIs to retrieve audit records and metrics.

## Project Structure

```text
VoiceGuard/
│
├── app/
│   ├── api/
│   │   └── conversations.py
│   │
│   ├── core/
│   │   ├── context_evaluator.py
│   │   ├── database.py
│   │   ├── policy_rules.py
│   │   └── rules.py
│   │
│   ├── models/
│   │   ├── audit.py
│   │   ├── conversation.py
│   │   └── policy.py
│   │
│   ├── services/
│   │   ├── audit_query_service.py
│   │   ├── audit_service.py
│   │   ├── hybrid_evaluator.py
│   │   ├── llm_evaluator.py
│   │   └── metrics_service.py
│   │
│   └── main.py
│
├── data/
│   └── company_policies.json
│
├── tests/
│
├── .env
├── .gitignore
├── requirements.txt
├── README.md
└── voiceguard.db
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd VoiceGuard
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Never commit your API key to GitHub.

### 5. Start the application

```bash
uvicorn app.main:app --reload
```

The application runs at:

`http://127.0.0.1:8000`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Health check |
| POST | `/conversations` | Audit a single conversation |
| POST | `/conversations/batch` | Audit multiple conversations |
| GET | `/conversations/{conversation_id}/audit` | Retrieve an audit |
| GET | `/audits` | Filter audits by risk |
| GET | `/metrics` | Retrieve audit metrics |

Interactive API documentation:

`http://127.0.0.1:8000/docs`

## Example Request

```json
{
  "conversation_id": "VG-001",
  "agent_id": "AGENT-001",
  "transcript": "Agent: I guarantee you will get 100 percent returns with zero risk."
}
```

## Example Audit Response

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
      "evidence": "zero risk"
    }
  ]
}
```

## Running Tests

Run the automated test suite:

```bash
pytest -v
```

The current development test suite contains 56 passing tests.

## Current Limitations

- The application currently audits text transcripts rather than processing live audio.
- SQLite is used for development persistence.
- Batch processing is currently synchronous.
- The current implementation does not include distributed background workers.
- Rule-based detection and LLM evaluation may produce false positives or miss violations.
- Large-scale performance has not yet been benchmarked.

## Future Improvements

- PostgreSQL integration.
- Redis-based background processing.
- Scalable asynchronous batch auditing.
- Dashboard for audit visualization.
- Advanced invariant verification.
- Load testing and performance benchmarking.
- Improved contextual evaluation and PII protection.

## Project Information

**Project:** VoiceGuard  
**Problem:** AI Voice Agent Safety & Invariant Verification  
**Challenge:** Yubi Engineering Campus Challenge
