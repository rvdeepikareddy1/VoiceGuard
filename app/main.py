from fastapi import FastAPI
from app.api.conversations import router as conversation_router
from app.services.metrics_service import get_audit_metrics

app = FastAPI(
    title="VoiceGuard",
    description="AI Voice Agent Safety & Invariant Verification",
    version="1.0.0"
)

app.include_router(conversation_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to VoiceGuard",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/metrics")
def audit_metrics():
    return get_audit_metrics()