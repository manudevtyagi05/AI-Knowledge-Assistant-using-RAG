from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents_into_chunks(
    documents: List[Document],
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> List[Document]:
    """
    Split LangChain Documents into smaller chunks while preserving metadata.

    Each returned chunk is still a LangChain Document object.
    """

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        add_start_index=True,
    )

    chunks = text_splitter.split_documents(documents)

    # Add a chunk index inside metadata for easier debugging and citations
    for index, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = index

    return chunks


def chunk_to_dicts(chunks: List[Document]) -> list[dict]:
    """
    Convert chunks to a serializable format for debugging or storage.
    """
    output = []

    for chunk in chunks:
        output.append(
            {
                "content": chunk.page_content,
                "metadata": chunk.metadata,
            }
        )

    return output
