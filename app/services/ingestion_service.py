from pathlib import Path

from sqlalchemy.orm import Session
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.repository.document_repo import DocumentRepository
from app.repository.chunk_repo import ChunkRepository
from app.vectorstore.faiss_store import FaissStore
from app.utils.helpers import ensure_directory


class IngestionService:
    def __init__(
        self,
        db: Session,
        upload_dir: str = "data/uploads",
        index_dir: str = "data/faiss_index",
    ):
        self.db = db
        self.upload_dir = Path(upload_dir)
        self.index_dir = Path(index_dir)

        ensure_directory(str(self.upload_dir))
        ensure_directory(str(self.index_dir))

        self.document_repo = DocumentRepository(db)
        self.chunk_repo = ChunkRepository(db)

    def ingest_pdf(self, filename: str, file_path: str) -> dict:
        source_path = Path(file_path)

        if not source_path.exists():
            raise FileNotFoundError(f"PDF not found: {file_path}")

        # 1) Create document record
        document = self.document_repo.create(
            filename=filename,
            file_path=str(source_path),
            status="uploaded",
        )
        self.db.commit()

        try:
            # 2) Mark as processing
            self.document_repo.update_status(document.id, "processing")
            self.db.commit()

            # 3) Load PDF pages
            loader = PyPDFLoader(str(source_path))
            pages = loader.load()

            # 4) Split into chunks
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                add_start_index=True,
            )
            chunks = splitter.split_documents(pages)

            # Add document metadata to each chunk before saving / indexing
            for index, chunk in enumerate(chunks):
                chunk.metadata["document_id"] = document.id
                chunk.metadata["chunk_index"] = index
                chunk.metadata["chunk_id"] = f"{document.id}-{index}"
                chunk.metadata["source"] = filename

                page_value = chunk.metadata.get("page")
                if page_value is not None:
                    try:
                        chunk.metadata["page"] = int(page_value) + 1
                    except (TypeError, ValueError):
                        chunk.metadata["page"] = None

            # 5) Save chunks to DB
            stored_chunks = self.chunk_repo.create_from_documents(
                document_id=document.id,
                chunks=chunks,
            )
            self.db.commit()

            # 6) Build/update FAISS
            vector_store = FaissStore(index_dir=str(self.index_dir))

            has_existing_index = self.index_dir.exists() and any(
                self.index_dir.iterdir()
            )

            if has_existing_index:
                try:
                    vector_store.load()
                    vector_store.add_documents(chunks)
                except Exception:
                    vector_store.build_from_documents(chunks)
            else:
                vector_store.build_from_documents(chunks)

            vector_store.save()

            # 7) Mark as processed
            self.document_repo.update_status(document.id, "processed")
            self.db.commit()

            return {
                "document_id": document.id,
                "filename": filename,
                "status": "processed",
                "pages_loaded": len(pages),
                "chunks_created": len(stored_chunks),
            }

        except Exception:
            self.db.rollback()
            try:
                self.document_repo.update_status(document.id, "failed")
                self.db.commit()
            except Exception:
                self.db.rollback()
            raise
