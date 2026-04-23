from sqlalchemy.orm import Session

from app.models.document import Document as DocumentModel
from app.utils.helpers import generate_id


class DocumentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self, filename: str, file_path: str, status: str = "uploaded"
    ) -> DocumentModel:
        document = DocumentModel(
            id=generate_id(),
            filename=filename,
            file_path=file_path,
            status=status,
        )
        self.db.add(document)
        self.db.flush()
        return document

    def get_by_id(self, document_id: str) -> DocumentModel | None:
        return (
            self.db.query(DocumentModel).filter(DocumentModel.id == document_id).first()
        )

    def update_status(self, document_id: str, status: str) -> DocumentModel | None:
        document = self.get_by_id(document_id)
        if document:
            document.status = status
            self.db.add(document)
            self.db.flush()
        return document

    def list_all(self) -> list[DocumentModel]:
        return (
            self.db.query(DocumentModel).order_by(DocumentModel.created_at.desc()).all()
        )
