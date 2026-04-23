from app.services.retrieval_service import RetrievalService


def test_retrieval():
    service = RetrievalService(index_dir="data/faiss_index")

    query = "What is this document about?"
    results = service.retrieve(query=query, top_k=5)

    print(f"Total results: {len(results)}")

    for i, item in enumerate(results, start=1):
        print(f"\nResult {i}")
        print(f"Score: {item.score}")
        print(f"Document ID: {item.citation.document_id}")
        print(f"Filename: {item.citation.filename}")
        print(f"Page: {item.citation.page_number}")
        print(f"Chunk Index: {item.citation.chunk_index}")
        print(f"Preview: {item.content[:300]}")


if __name__ == "__main__":
    test_retrieval()
