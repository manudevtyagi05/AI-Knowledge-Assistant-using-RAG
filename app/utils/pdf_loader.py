from pathlib import Path
from typing import List

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document


def load_pdf_pages(file_path: str) -> List[Document]:
    """
    Load a PDF file page by page using LangChain PyPDFLoader.

    Returns a list of LangChain Document objects.
    Each document contains:
    - page_content
    - metadata (including source and page)
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {file_path}")

    loader = PyPDFLoader(str(path), mode="page")
    documents = loader.load()

    return documents
