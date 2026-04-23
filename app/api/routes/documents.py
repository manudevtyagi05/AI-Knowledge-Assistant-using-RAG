from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.repository.document_repo import DocumentRepository
from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.document import (
    DocumentIngestResponse,
    DocumentListResponse,
    DocumentOut,
)
from app.services.ingestion_service import IngestionService
from app.services.rag_service import RAGService
from app.utils.helpers import ensure_directory

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post(
    "/upload",
    response_model=DocumentIngestResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file name provided.")

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    ensure_directory("data/uploads")

    safe_name = f"{uuid4()}_{Path(file.filename).name}"
    file_path = Path("data/uploads") / safe_name

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    file_path.write_bytes(content)

    try:
        service = IngestionService(db=db)
        result = service.ingest_pdf(
            filename=file.filename,
            file_path=str(file_path),
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Upload/ingestion failed: {str(e)}"
        ) from e


@router.get("", response_model=DocumentListResponse, status_code=status.HTTP_200_OK)
def list_documents(db: Session = Depends(get_db)):
    try:
        repo = DocumentRepository(db)
        documents = repo.list_all()

        return {
            "documents": [
                DocumentOut.model_validate(document) for document in documents
            ]
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to fetch documents: {str(e)}"
        ) from e


@router.get(
    "/{document_id}", response_model=DocumentOut, status_code=status.HTTP_200_OK
)
def get_document(document_id: str, db: Session = Depends(get_db)):
    try:
        repo = DocumentRepository(db)
        document = repo.get_by_id(document_id)

        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        return DocumentOut.model_validate(document)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to fetch document: {str(e)}"
        ) from e


@router.post(
    "/{document_id}/chat", response_model=ChatResponse, status_code=status.HTTP_200_OK
)
def chat_with_document(
    document_id: str,
    payload: ChatRequest,
    db: Session = Depends(get_db),
):
    try:
        service = RAGService(db=db, index_dir="data/faiss_index")
        result = service.answer_question(
            question=payload.question,
            top_k=payload.top_k,
            conversation_id=payload.conversation_id,
            document_id=document_id,
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Document chat failed: {str(e)}"
        ) from e
