from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ConversationDetailResponse,
    ConversationListResponse,
    ConversationOut,
    MessageOut,
)
from app.services.conversation_service import ConversationService
from app.services.rag_service import RAGService

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/ask", response_model=ChatResponse, status_code=status.HTTP_200_OK)
def ask_question(payload: ChatRequest, db: Session = Depends(get_db)):
    try:
        service = RAGService(db=db, index_dir="data/faiss_index")
        result = service.answer_question(
            question=payload.question,
            top_k=payload.top_k,
            conversation_id=payload.conversation_id,
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Chat request failed: {str(e)}"
        ) from e


@router.get("/history/{conversation_id}", response_model=ConversationDetailResponse)
def get_history(conversation_id: str, db: Session = Depends(get_db)):
    service = ConversationService(db)
    result = service.get_conversation_with_messages(conversation_id)

    if not result:
        raise HTTPException(status_code=404, detail="Conversation not found")

    conversation, messages = result

    return {
        "conversation": ConversationOut.model_validate(conversation),
        "messages": [MessageOut.model_validate(m) for m in messages],
    }


@router.get("/conversations", response_model=ConversationListResponse)
def list_conversations(db: Session = Depends(get_db)):
    service = ConversationService(db)
    conversations = service.list_conversations()

    return {
        "conversations": [
            ConversationOut.model_validate(conv) for conv in conversations
        ]
    }
