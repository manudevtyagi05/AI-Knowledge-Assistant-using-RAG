from app.utils.pdf_loader import load_pdf_pages
from app.utils.chunker import split_documents_into_chunks
from app.vectorstore.faiss_store import FaissStore


def test_faiss():
    file_path = "data/uploads/sample.pdf"

    print("Loading PDF...")
    pages = load_pdf_pages(file_path)
    print(f"Pages loaded: {len(pages)}")

    print("\nChunking pages...")
    chunks = split_documents_into_chunks(
        documents=pages,
        chunk_size=1000,
        chunk_overlap=200,
    )
    print(f"Chunks created: {len(chunks)}")

    print("\nBuilding FAISS store...")
    vector_store = FaissStore(index_dir="data/faiss_index")
    vector_store.build_from_documents(chunks)

    print("Saving FAISS index...")
    vector_store.save()

    print("Reloading FAISS index...")
    vector_store.load()

    query = "What is this document about?"
    print(f"\nSearching for: {query}")
    results = vector_store.similarity_search_with_score(query, k=3)

    print(f"Top results found: {len(results)}")
    for i, (doc, score) in enumerate(results, start=1):
        print(f"\nResult {i}")
        print(f"Score: {score}")
        print(f"Source: {doc.metadata.get('source')}")
        print(f"Page: {doc.metadata.get('page')}")
        print(f"Chunk index: {doc.metadata.get('chunk_index')}")
        print(f"Content preview: {doc.page_content[:400]}")


if __name__ == "__main__":
    test_faiss()
