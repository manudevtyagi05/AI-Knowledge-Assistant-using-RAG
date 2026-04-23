from app.utils.pdf_loader import load_pdf_pages
from app.utils.chunker import split_documents_into_chunks


def test_chunking():
    file_path = "data/uploads/sample.pdf"

    pages = load_pdf_pages(file_path)
    print(f"Loaded pages: {len(pages)}")

    chunks = split_documents_into_chunks(
        documents=pages,
        chunk_size=1000,
        chunk_overlap=200,
    )

    print(f"Total chunks created: {len(chunks)}")

    for i, chunk in enumerate(chunks[:5], start=1):
        print(f"\nChunk {i}")
        print(f"Chunk index: {chunk.metadata.get('chunk_index')}")
        print(f"Source: {chunk.metadata.get('source')}")
        print(f"Page: {chunk.metadata.get('page')}")
        print(f"Start index: {chunk.metadata.get('start_index')}")
        print(f"Content preview: {chunk.page_content[:400]}")


if __name__ == "__main__":
    test_chunking()
