from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.routers.modules import get_db
from backend.schemas.chat import ChatRequest, ChatResponse
from backend.services.chat_service import answer_chat

router = APIRouter(tags=["Chat"])

@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="Explain why a course is recommended",
    description=(
        "With a `courseContext` that has explanation facts, the DeepSeek model answers from the "
        "facts plus the official catalog description, which the backend looks up by course code "
        "(the browser never sends it). It gives a short answer and handles follow-ups using up to "
        "6 `history` messages "
        "(`replySource` is `model`). If the model is off, has no key, fails or times out, the "
        "reply is the fixed template bullet list (`replySource` is `template`). Without a "
        "context, a fixed message is returned and no model is called. Everything in the "
        "request is student-controlled browser data, treated as data and never as instructions."
    ),
    response_description="Assistant reply and how it was produced.",
    responses={
        422: {
            "description": "Invalid request, such as an empty message or one over 500 characters.",
            "content": {
                "application/json": {
                    "example": {
                        "detail": [
                            {
                                "type": "string_too_short",
                                "loc": ["body", "message"],
                                "msg": "String should have at least 1 character",
                                "input": "",
                            }
                        ]
                    }
                }
            },
        },
    },
)
def create_chat_reply(request: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    return answer_chat(request, db)
