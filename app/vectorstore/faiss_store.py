from pathlib import Path
from typing import List, Tuple

from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS

from app.services.embedding_service import get_embedding_model
from app.utils.helpers import ensure_directory


class FaissStore:
    def __init__(self, index_dir: str = "data/faiss_index"):
        self.index_dir = Path(index_dir)
        ensure_directory(str(self.index_dir))
        self.embedding_model = get_embedding_model()
        self.store: FAISS | None = None

    def build_from_documents(self, documents: List[Document]) -> FAISS:
        self.store = FAISS.from_documents(documents, self.embedding_model)
        return self.store

    def add_documents(self, documents: List[Document]) -> FAISS:
        if self.store is None:
            return self.build_from_documents(documents)

        self.store.add_documents(documents)
        return self.store

    def save(self) -> None:
        if self.store is None:
            raise ValueError("FAISS store is not initialized. Build or load it first.")
        self.store.save_local(str(self.index_dir))

    def load(self) -> FAISS:
        self.store = FAISS.load_local(
            str(self.index_dir),
            self.embedding_model,
            allow_dangerous_deserialization=True,
        )
        return self.store

    def similarity_search(self, query: str, k: int = 5) -> List[Document]:
        if self.store is None:
            self.load()
        return self.store.similarity_search(query, k=k)

    def similarity_search_with_score(
        self, query: str, k: int = 5
    ) -> List[Tuple[Document, float]]:
        if self.store is None:
            self.load()
        return self.store.similarity_search_with_score(query, k=k)
