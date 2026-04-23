from app.services.rag_service import RAGService


def test_rag():
    service = RAGService(index_dir="data/faiss_index")

    question = "What is this document about?"
    result = service.answer_question(
        question=question,
        top_k=5,
        document_id=None,
        conversation_id=None,
    )

    print("\n=== ANSWER ===")
    print(result.answer)

    print("\n=== SOURCES USED ===")
    print(result.sources_used)

    print("\n=== CITATIONS ===")
    for citation in result.citations:
        print(
            f"- {citation.filename} | page {citation.page_number} | "
            f"chunk {citation.chunk_index} | score {citation.score}"
        )


if __name__ == "__main__":
    test_rag()
