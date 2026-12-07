from fastapi import APIRouter

from backend.schemas.chat import ChatRequest, ChatResponse
from backend.services.chat_service import answer_chat

router = APIRouter(tags=["Chat"])

@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="Explain why a course is recommended (template stub)",
    description=(
        "Stub chat endpoint with no AI model. With a `courseContext`, it replies with the "
        "recommendation's plain-English explanation facts as bullet points. Without one, it "
        "returns a fixed message. Everything in the request is student-controlled browser "
        "data and is only re-emitted, never interpreted. A language model will replace the "
        "templates behind this same endpoint later."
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
def create_chat_reply(request: ChatRequest) -> ChatResponse:
    return answer_chat(request)
