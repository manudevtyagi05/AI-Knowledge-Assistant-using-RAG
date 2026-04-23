from datetime import datetime
from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ErrorResponse(BaseModel):
    detail: str


class Citation(BaseSchema):
    document_id: str
    filename: str
    chunk_id: str
    page_number: int | None = None
    chunk_index: int
    score: float
    content: str


class StatusResponse(BaseModel):
    message: str
    status: str = "success"
    timestamp: datetime | None = None
