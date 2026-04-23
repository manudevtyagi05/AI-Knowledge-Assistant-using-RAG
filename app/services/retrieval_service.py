from dataclasses import dataclass
from typing import List, Optional

from langchain_core.documents import Document

from app.schemas.common import Citation
from app.vectorstore.faiss_store import FaissStore


@dataclass
class RetrievedChunk:
    content: str
    score: float
    citation: Citation


class RetrievalService:
    def __init__(self, index_dir: str = "data/faiss_index"):
        self.vector_store = FaissStore(index_dir=index_dir)

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        document_id: Optional[str] = None,
    ) -> List[RetrievedChunk]:
        """
        Retrieve top-k matching chunks for a query.

        If document_id is provided, results are filtered to that document.
        """
        results = self.vector_store.similarity_search_with_score(query, k=top_k * 3)

        retrieved: List[RetrievedChunk] = []

        for doc, score in results:
            if document_id and doc.metadata.get("document_id") != document_id:
                continue

            citation = self._to_citation(doc, score)
            retrieved.append(
                RetrievedChunk(
                    content=doc.page_content,
                    score=score,
                    citation=citation,
                )
            )

            if len(retrieved) >= top_k:
                break

        return retrieved

    def build_context(self, retrieved_chunks: List[RetrievedChunk]) -> str:
        """
        Build a single context string for the LLM prompt.
        """
        context_parts = []

        for i, item in enumerate(retrieved_chunks, start=1):
            source_label = f"[Source {i}] {item.citation.filename}, page {item.citation.page_number}"
            context_parts.append(f"{source_label}\n{item.content}")

        return "\n\n".join(context_parts)

    def get_citations(self, retrieved_chunks: List[RetrievedChunk]) -> List[Citation]:
        """
        Return citation objects only.
        """
        return [item.citation for item in retrieved_chunks]

    def _to_citation(self, doc: Document, score: float) -> Citation:
        """
        Convert a LangChain Document into a citation object.
        """
        metadata = doc.metadata or {}

        page_number = metadata.get("page")
        if page_number is not None:
            try:
                page_number = int(page_number) + 1
            except (TypeError, ValueError):
                page_number = None

        return Citation(
            document_id=str(metadata.get("document_id", "")),
            filename=(
                str(metadata.get("source", "")).split("/")[-1]
                if metadata.get("source")
                else "unknown"
            ),
            chunk_id=str(metadata.get("chunk_id", metadata.get("id", ""))),
            page_number=page_number,
            chunk_index=int(metadata.get("chunk_index", 0)),
            score=float(score),
            content=doc.page_content[:500],
        )
