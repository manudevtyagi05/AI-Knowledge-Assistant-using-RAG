from datetime import datetime
from pydantic import BaseModel

from app.schemas.common import BaseSchema


class DocumentUploadResponse(BaseSchema):
    id: str
    filename: str
    status: str
    created_at: datetime


class DocumentOut(BaseSchema):
    id: str
    filename: str
    file_path: str
    status: str
    created_at: datetime


class DocumentListResponse(BaseModel):
    documents: list[DocumentOut]


class ChunkOut(BaseSchema):
    id: str
    document_id: str
    chunk_index: int
    page_number: int | None = None
    content: str
    vector_id: str | None = None
    created_at: datetime


class DocumentIngestResponse(BaseSchema):
    document_id: str
    filename: str
    status: str
    pages_loaded: int
    chunks_created: int
