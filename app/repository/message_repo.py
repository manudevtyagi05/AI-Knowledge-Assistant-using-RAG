from sqlalchemy.orm import Session

from app.models.message import Message
from app.utils.helpers import generate_id


class MessageRepository:
    def __init__(self, db: Session):
        self.db = db

    def add_message(self, conversation_id: str, role: str, content: str) -> Message:
        message = Message(
            id=generate_id(),
            conversation_id=conversation_id,
            role=role,
            content=content,
        )
        self.db.add(message)
        self.db.flush()
        return message

    def get_recent_messages(
        self, conversation_id: str, limit: int = 6
    ) -> list[Message]:
        messages = (
            self.db.query(Message)
            .filter(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
            .all()
        )
        return list(reversed(messages))
