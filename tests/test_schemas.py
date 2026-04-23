from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.document import DocumentOut


def test_schemas():
    chat_req = ChatRequest(question="What is this document about?")
    print("ChatRequest:", chat_req)

    doc = DocumentOut(
        id="doc-1",
        filename="sample.pdf",
        file_path="data/uploads/sample.pdf",
        status="uploaded",
        created_at="2026-04-22T00:00:00",
    )
    print("DocumentOut:", doc)

    chat_resp = ChatResponse(
        answer="This is a sample answer.",
        conversation_id="conv-1",
        citations=[],
        sources_used=0,
    )
    print("ChatResponse:", chat_resp)


if __name__ == "__main__":
    test_schemas()
