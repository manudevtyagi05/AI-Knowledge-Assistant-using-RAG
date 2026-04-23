from sqlalchemy.orm import Session

from langchain_core.messages import HumanMessage, AIMessage

from app.repository.conversation_repo import ConversationRepository
from app.repository.message_repo import MessageRepository


class ConversationService:
    def __init__(self, db: Session):
        self.db = db
        self.conversation_repo = ConversationRepository(db)
        self.message_repo = MessageRepository(db)

    def get_or_create_conversation(
        self, conversation_id: str | None = None, first_question: str | None = None
    ):
        if conversation_id:
            conversation = self.conversation_repo.get_by_id(conversation_id)
            if conversation:
                return conversation

        title = (
            self._make_title(first_question) if first_question else "New Conversation"
        )
        conversation = self.conversation_repo.create(title=title)
        self.db.commit()
        return conversation

    def add_user_message(self, conversation_id: str, content: str):
        message = self.message_repo.add_message(conversation_id, "user", content)
        self.db.commit()
        return message

    def add_assistant_message(self, conversation_id: str, content: str):
        message = self.message_repo.add_message(conversation_id, "assistant", content)
        self.db.commit()
        return message

    def get_chat_history(self, conversation_id: str, limit: int = 6):
        messages = self.message_repo.get_recent_messages(conversation_id, limit=limit)

        history = []
        for msg in messages:
            if msg.role == "user":
                history.append(HumanMessage(content=msg.content))
            elif msg.role == "assistant":
                history.append(AIMessage(content=msg.content))

        return history

    def get_conversation_with_messages(self, conversation_id: str):
        conversation = self.conversation_repo.get_by_id(conversation_id)
        if not conversation:
            return None
        messages = self.message_repo.get_recent_messages(conversation_id, limit=1000)
        return conversation, messages

    def list_conversations(self):
        return self.conversation_repo.list_all()

    def _make_title(self, question: str | None) -> str:
        if not question:
            return "New Conversation"
        question = question.strip()
        return question[:50] + ("..." if len(question) > 50 else "")
