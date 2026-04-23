from typing import Optional

from sqlalchemy.orm import Session

from app.schemas.chat import ChatResponse
from app.services.conversation_service import ConversationService
from app.services.llm_service import get_chat_model
from app.services.retrieval_service import RetrievalService
from app.utils.prompts import build_rag_prompt


class RAGService:
    def __init__(self, db: Session, index_dir: str = "data/faiss_index"):
        self.db = db
        self.retrieval_service = RetrievalService(index_dir=index_dir)
        self.llm = get_chat_model()
        self.prompt = build_rag_prompt()
        self.conversation_service = ConversationService(db)

    def answer_question(
        self,
        question: str,
        top_k: int = 5,
        conversation_id: Optional[str] = None,
        document_id: Optional[str] = None,
    ) -> ChatResponse:
        conversation = self.conversation_service.get_or_create_conversation(
            conversation_id=conversation_id,
            first_question=question,
        )

        self.conversation_service.add_user_message(conversation.id, question)

        retrieved_chunks = self.retrieval_service.retrieve(
            query=question,
            top_k=top_k,
            document_id=document_id,
        )

        if not retrieved_chunks:
            answer_text = (
                "I could not find enough relevant information in the selected document."
            )
            self.conversation_service.add_assistant_message(
                conversation.id, answer_text
            )

            return ChatResponse(
                answer=answer_text,
                conversation_id=conversation.id,
                citations=[],
                sources_used=0,
            )

        context = self.retrieval_service.build_context(retrieved_chunks)
        citations = self.retrieval_service.get_citations(retrieved_chunks)
        chat_history = self.conversation_service.get_chat_history(
            conversation.id, limit=6
        )

        chain = self.prompt | self.llm
        response = chain.invoke(
            {
                "question": question,
                "context": context,
                "chat_history": chat_history,
            }
        )

        answer_text = getattr(response, "content", str(response)).strip()
        self.conversation_service.add_assistant_message(conversation.id, answer_text)

        return ChatResponse(
            answer=answer_text,
            conversation_id=conversation.id,
            citations=citations,
            sources_used=len(retrieved_chunks),
        )
