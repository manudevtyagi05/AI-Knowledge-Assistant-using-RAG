from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.utils.helpers import generate_id


class ConversationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, title: str = "New Conversation") -> Conversation:
        conversation = Conversation(
            id=generate_id(),
            title=title,
        )
        self.db.add(conversation)
        self.db.flush()
        return conversation

    def get_by_id(self, conversation_id: str) -> Conversation | None:
        return (
            self.db.query(Conversation)
            .filter(Conversation.id == conversation_id)
            .first()
        )

    def list_all(self) -> list[Conversation]:
        return (
            self.db.query(Conversation).order_by(Conversation.created_at.desc()).all()
        )
