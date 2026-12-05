
from fastapi import APIRouter, HTTPException, Query

from src.models.conversation import (
    ConversationRequest,
    BatchConversationRequest
)
from src.models.audit import AuditResult, Violation

from src.services.hybrid_evaluator import evaluate_hybrid

from src.services.audit_service import (
    get_existing_audit,
    get_transcript_hash,
    generate_transcript_hash,
    save_audit,
    DuplicateConversationError
)

from src.services.audit_query_service import get_audits_by_risk


router = APIRouter()


def process_conversation(request: ConversationRequest):

    existing_audit = get_existing_audit(request.conversation_id)

    if existing_audit:
        stored_hash = get_transcript_hash(request.conversation_id)
        incoming_hash = generate_transcript_hash(request.transcript)

        if stored_hash and stored_hash != incoming_hash:
            raise HTTPException(
                status_code=409,
                detail="Conversation ID already exists with different content"
            )

        return existing_audit

    violations = evaluate_hybrid(request.transcript)

    if any(v["severity"] == "critical" for v in violations):
        risk_level = "critical"
    elif any(v["severity"] == "high" for v in violations):
        risk_level = "high"
    elif any(v["severity"] == "medium" for v in violations):
        risk_level = "medium"
    else:
        risk_level = "low"

    result = AuditResult(
        conversation_id=request.conversation_id,
        status="completed",
        risk_level=risk_level,
        violations=[Violation(**v) for v in violations]
    )

    try:
        return save_audit(result, request.transcript)

    except DuplicateConversationError:
        raise HTTPException(
            status_code=409,
            detail="Conversation ID already exists with different content"
        )


@router.post("/conversations", response_model=AuditResult)
def receive_conversation(request: ConversationRequest):
    return process_conversation(request)


@router.post("/conversations/batch", response_model=list[AuditResult])
def receive_batch(request: BatchConversationRequest):
    return [
        process_conversation(conversation)
        for conversation in request.conversations
    ]


@router.get("/audits")
def filter_audits(
    risk_level: str,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    allowed_levels = ["critical", "high", "medium", "low"]

    if risk_level not in allowed_levels:
        raise HTTPException(
            status_code=400,
            detail="Invalid risk level"
        )

    return get_audits_by_risk(risk_level, limit, offset)


@router.get(
    "/conversations/{conversation_id}/audit",
    response_model=AuditResult
)
def retrieve_audit(conversation_id: str):

    result = get_existing_audit(conversation_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Audit record not found"
        )

    return result
