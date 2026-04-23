from datetime import datetime
from pydantic import BaseModel

from app.schemas.common import BaseSchema, Citation


class ChatRequest(BaseModel):
    question: str
    conversation_id: str | None = None
    top_k: int = 5


class MessageOut(BaseSchema):
    id: str
    conversation_id: str
    role: str
    content: str
    created_at: datetime


class ConversationOut(BaseSchema):
    id: str
    title: str
    created_at: datetime


class ConversationListResponse(BaseModel):
    conversations: list[ConversationOut]


class ConversationDetailResponse(BaseModel):
    conversation: ConversationOut
    messages: list[MessageOut]


class ChatResponse(BaseModel):
    answer: str
    conversation_id: str | None = None
    citations: list[Citation] = []
    sources_used: int = 0
