from sqlalchemy.orm import Session
from langchain_core.documents import Document as LCDocument

from app.models.chunk import Chunk as ChunkModel
from app.utils.helpers import generate_id


class ChunkRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_from_documents(
        self,
        document_id: str,
        chunks: list[LCDocument],
    ) -> list[ChunkModel]:
        created_chunks: list[ChunkModel] = []

        for index, chunk in enumerate(chunks):
            chunk_id = generate_id()

            page_number = chunk.metadata.get("page")
            if page_number is not None:
                try:
                    page_number = int(page_number)
                except (TypeError, ValueError):
                    page_number = None

            chunk_row = ChunkModel(
                id=chunk_id,
                document_id=document_id,
                chunk_index=index,
                page_number=page_number,
                content=chunk.page_content,
                vector_id=chunk_id,
            )
            self.db.add(chunk_row)
            created_chunks.append(chunk_row)

        self.db.flush()
        return created_chunks

    def get_by_document_id(self, document_id: str) -> list[ChunkModel]:
        return (
            self.db.query(ChunkModel)
            .filter(ChunkModel.document_id == document_id)
            .order_by(ChunkModel.chunk_index.asc())
            .all()
        )
