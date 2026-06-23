from fastapi import APIRouter

from app.models import ChatRequest, FeedbackRequest
from app.services.log_service import write_feedback_log
from app.services.memory_service import clear_history
from app.services.rag_service import answer_question


router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat")
def chat(request: ChatRequest):
    return answer_question(request.question, request.session_id)


@router.post("/chat/clear/{session_id}")
def clear(session_id: str):
    clear_history(session_id)
    return {"ok": True}


@router.post("/feedback")
def feedback(request: FeedbackRequest):
    write_feedback_log(request.model_dump())
    return {"ok": True, "message": "感谢反馈，已记录。"}
