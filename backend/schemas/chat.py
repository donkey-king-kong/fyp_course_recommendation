from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

from backend.schemas.recommendation import RecommendationMarketDetail

class ChatExplanationFact(BaseModel):
    kind: str = Field(max_length=30, description="Fact kind, for example career or readiness.", examples=["career"])
    text: str = Field(
        max_length=300,
        description="One plain-English fact sentence copied from the recommendation.",
        examples=["Has no prerequisites."],
    )

class ChatCourseContext(BaseModel):
    courseCode: str = Field(max_length=20, description="Recommended course code.", examples=["SC4063"])
    title: str = Field(max_length=200, description="Recommended course title.", examples=["Information Security"])
    careerGoal: str = Field(max_length=100, description="Career goal label shown to the student.", examples=["Software Engineer"])
    recommendationSource: Literal["career", "interest"] = Field(
        description="'career' for career-ranked picks, 'interest' for interest alternatives.",
        examples=["career"],
    )
    explanationFacts: list[ChatExplanationFact] = Field(
        default_factory=list,
        max_length=12,
        description="Facts from the recommendation response. Browser-controlled, so untrusted.",
    )
    marketDetail: Optional[RecommendationMarketDetail] = Field(
        default=None,
        description="Optional job-market numbers from the recommendation response.",
    )

class ChatHistoryMessage(BaseModel):
    role: Literal["student", "assistant"] = Field(description="Who wrote the earlier message.", examples=["student"])
    text: str = Field(max_length=2000, description="Earlier message text.", examples=["Why is SC4063 recommended for me?"])

class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=500,
        description="The student's message, 1 to 500 characters after trimming whitespace.",
        examples=["Why is SC4063 recommended for me?"],
    )
    courseContext: Optional[ChatCourseContext] = Field(
        default=None,
        description="The recommended course the student is asking about. Contains no personal data.",
    )
    history: list[ChatHistoryMessage] = Field(
        default_factory=list,
        max_length=6,
        description="Up to 6 earlier messages, oldest first, so follow-ups keep context. Optional.",
    )

    @field_validator("message")
    @classmethod
    def strip_message(cls, value: str) -> str:
        stripped = value.strip()

        if not stripped:
            raise ValueError("message must not be empty.")

        return stripped

class ChatResponse(BaseModel):
    reply: str = Field(
        description="Assistant reply. Bullet lines start with '- '.",
        examples=["Here's why SC4063 Information Security is recommended for your Software Engineer goal:\n- Has no prerequisites."],
    )
    replySource: Literal["template", "model"] = Field(
        description="How the reply was produced. 'template' means fixed sentence templates; 'model' means AI-written from the recommendation facts.",
        examples=["model"],
    )
